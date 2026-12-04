"""Read the tracks of a Live Set: name, kind, on/off, clips, and their devices and automation."""

import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.parts.automation import summarize_track_automation
from ableton_vcs.als.parts.devices import summarize_devices
from ableton_vcs.als.xml_values import is_switched_on, value_at
from ableton_vcs.core.models.project_summary import TrackKind, TrackSummary

_TRACK_KIND_BY_XML_TAG = {
    "AudioTrack": TrackKind.AUDIO,
    "MidiTrack": TrackKind.MIDI,
    "GroupTrack": TrackKind.GROUP,
    "ReturnTrack": TrackKind.RETURN,
}
_CLIP_XML_TAGS = ("AudioClip", "MidiClip")


def summarize_tracks(
    live_set: ElementTree.Element, main_track: ElementTree.Element | None
) -> list[TrackSummary]:
    """The set's tracks in Live's order, followed by the main track."""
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
        devices=tuple(summarize_devices(track_element)),
        clip_count=len(clips),
        is_active=is_switched_on(track_element, "DeviceChain/Mixer/Speaker/Manual"),
        deactivated_clip_count=sum(1 for clip in clips if value_at(clip, "Disabled") == "true"),
        automations=tuple(summarize_track_automation(track_element)),
    )


def _read_track_name(track_element: ElementTree.Element) -> str:
    user_name = value_at(track_element, "Name/UserName")
    effective_name = value_at(track_element, "Name/EffectiveName")
    return user_name or effective_name or "Untitled"
