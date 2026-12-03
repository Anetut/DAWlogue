"""Turn a parsed Live Set XML tree into a ProjectSummary.

Ableton's XML differs between versions; every lookup here is tolerant of missing elements so an
unusual set yields a partial summary instead of an error.
"""

import hashlib
import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.device_names import display_name_for_device_tag
from ableton_vcs.als.sample_references import find_external_sample_paths, find_sample_paths
from ableton_vcs.core.models.project_summary import (
    DeviceSummary,
    ProjectSummary,
    TrackKind,
    TrackSummary,
)

_TRACK_KIND_BY_XML_TAG = {
    "AudioTrack": TrackKind.AUDIO,
    "MidiTrack": TrackKind.MIDI,
    "GroupTrack": TrackKind.GROUP,
    "ReturnTrack": TrackKind.RETURN,
}
# Live 12 renamed the master track to "Main".
_MAIN_TRACK_XML_TAGS = ("MainTrack", "MasterTrack")
_PLUGIN_DEVICE_XML_TAGS = frozenset({"PluginDevice", "AuPluginDevice"})
_PLUGIN_NAME_PATHS = (
    "PluginDesc/VstPluginInfo/PlugName",
    "PluginDesc/Vst3PluginInfo/Name",
    "PluginDesc/AuPluginInfo/Name",
)
_CLIP_XML_TAGS = ("AudioClip", "MidiClip")
_FINGERPRINT_LENGTH = 16
# Live encodes the time signature as 99 * log2(denominator) + (numerator - 1); 201 means 4/4.
_TIME_SIGNATURE_DENOMINATOR_STEP = 99


def extract_project_summary(ableton_root: ElementTree.Element) -> ProjectSummary:
    """Read tempo, time signature, tracks with their devices, and referenced samples."""
    live_set = ableton_root.find("LiveSet")
    if live_set is None:
        live_set = ElementTree.Element("LiveSet")
    main_track = _find_main_track(live_set)
    return ProjectSummary(
        live_version=ableton_root.get("Creator"),
        tempo_bpm=_read_tempo(main_track),
        time_signature=_read_time_signature(main_track),
        tracks=tuple(_summarize_tracks(live_set, main_track)),
        sample_paths=tuple(find_sample_paths(ableton_root)),
        external_sample_paths=tuple(find_external_sample_paths(ableton_root)),
    )


def _find_main_track(live_set: ElementTree.Element) -> ElementTree.Element | None:
    for tag in _MAIN_TRACK_XML_TAGS:
        main_track = live_set.find(tag)
        if main_track is not None:
            return main_track
    return None


def _read_tempo(main_track: ElementTree.Element | None) -> float | None:
    tempo_value = _value_at(main_track, "DeviceChain/Mixer/Tempo/Manual")
    try:
        return float(tempo_value) if tempo_value is not None else None
    except ValueError:
        return None


def _read_time_signature(main_track: ElementTree.Element | None) -> str | None:
    encoded_value = _value_at(main_track, "DeviceChain/Mixer/TimeSignature/Manual")
    if encoded_value is None or not encoded_value.isdigit():
        return None
    denominator_power, numerator_minus_one = divmod(
        int(encoded_value), _TIME_SIGNATURE_DENOMINATOR_STEP
    )
    return f"{numerator_minus_one + 1}/{2**denominator_power}"


def _summarize_tracks(
    live_set: ElementTree.Element, main_track: ElementTree.Element | None
) -> list[TrackSummary]:
    tracks_element = live_set.find("Tracks")
    track_elements = list(tracks_element) if tracks_element is not None else []
    summaries = [
        _summarize_track(element, _TRACK_KIND_BY_XML_TAG[element.tag])
        for element in track_elements
        if element.tag in _TRACK_KIND_BY_XML_TAG
    ]
    if main_track is not None:
        summaries.append(_summarize_track(main_track, TrackKind.MAIN))
    return summaries


def _summarize_track(track_element: ElementTree.Element, kind: TrackKind) -> TrackSummary:
    clips = [clip for tag in _CLIP_XML_TAGS for clip in track_element.iter(tag)]
    return TrackSummary(
        track_id=track_element.get("Id", ""),
        name=_read_track_name(track_element),
        kind=kind,
        devices=tuple(_summarize_devices(track_element)),
        clip_count=len(clips),
        is_active=_is_switched_on(track_element, "DeviceChain/Mixer/Speaker/Manual"),
        deactivated_clip_count=sum(1 for clip in clips if _value_at(clip, "Disabled") == "true"),
    )


def _read_track_name(track_element: ElementTree.Element) -> str:
    user_name = _value_at(track_element, "Name/UserName")
    effective_name = _value_at(track_element, "Name/EffectiveName")
    return user_name or effective_name or "Untitled"


def _summarize_devices(track_element: ElementTree.Element) -> list[DeviceSummary]:
    devices_element = track_element.find("DeviceChain/DeviceChain/Devices")
    if devices_element is None:
        return []
    return [_summarize_device(device_element) for device_element in devices_element]


def _summarize_device(device_element: ElementTree.Element) -> DeviceSummary:
    is_on = _is_switched_on(device_element, "On/Manual")
    if device_element.tag in _PLUGIN_DEVICE_XML_TAGS:
        return DeviceSummary(
            name=_read_plugin_name(device_element),
            plugin_state_fingerprint=_fingerprint_plugin_state(device_element),
            is_on=is_on,
        )
    user_name = _value_at(device_element, "UserName")
    name = user_name or display_name_for_device_tag(device_element.tag)
    return DeviceSummary(name=name, is_on=is_on)


def _read_plugin_name(device_element: ElementTree.Element) -> str:
    for path in _PLUGIN_NAME_PATHS:
        plugin_name = _value_at(device_element, path)
        if plugin_name:
            return plugin_name
    return "Unknown plugin"


def _fingerprint_plugin_state(device_element: ElementTree.Element) -> str:
    """Plugin state is an opaque binary blob: we can tell *that* it changed, not *how*."""
    digest = hashlib.sha256()
    plugin_description = device_element.find("PluginDesc")
    if plugin_description is not None:
        for element in plugin_description.iter():
            digest.update(_describe_for_fingerprint(element).encode("utf-8"))
    return digest.hexdigest()[:_FINGERPRINT_LENGTH]


def _describe_for_fingerprint(element: ElementTree.Element) -> str:
    # Live renumbers internal object ids on every save; they say nothing about the plugin's
    # settings, and including them would report "settings changed" after every Ctrl+S.
    attributes = sorted((name, value) for name, value in element.attrib.items() if name != "Id")
    return f"<{element.tag} {attributes} {(element.text or '').strip()}>"


def _is_switched_on(element: ElementTree.Element, switch_path: str) -> bool:
    """On/off switches are <Manual Value="true|false"/>; a missing switch means "on"."""
    return _value_at(element, switch_path) != "false"


def _value_at(element: ElementTree.Element | None, path: str) -> str | None:
    """Ableton stores most scalars as <Tag Value="..."/>; return that Value or None."""
    if element is None:
        return None
    found = element.find(path)
    return found.get("Value") if found is not None else None
