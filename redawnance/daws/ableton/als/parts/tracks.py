"""Read the tracks of a Live Set: name, kind, color, on/off, and everything on each track."""

import xml.etree.ElementTree as ElementTree

from redawnance.core.models.project_summary import TrackKind, TrackSummary
from redawnance.daws.ableton.als.parts.automation import (
    find_automated_target_ids,
    summarize_track_automation,
)
from redawnance.daws.ableton.als.parts.clips import summarize_arrangement_clips
from redawnance.daws.ableton.als.parts.devices import summarize_devices
from redawnance.daws.ableton.als.parts.mixer import summarize_mixer
from redawnance.daws.ableton.als.parts.notes import read_session_notes
from redawnance.daws.ableton.als.xml_values import is_switched_on, value_at

_TRACK_KIND_BY_XML_TAG = {
    "AudioTrack": TrackKind.AUDIO,
    "MidiTrack": TrackKind.MIDI,
    "GroupTrack": TrackKind.GROUP,
    "ReturnTrack": TrackKind.RETURN,
}
_CLIP_XML_TAGS = ("AudioClip", "MidiClip")
# Live 11 renamed <ColorIndex> to <Color>; both hold an index into Live's color palette.
_COLOR_XML_TAGS = ("Color", "ColorIndex")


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
    automated_target_ids = find_automated_target_ids(track_element)
    return TrackSummary(
        track_id=track_element.get("Id", ""),
        name=_read_track_name(track_element),
        kind=kind,
        devices=tuple(summarize_devices(track_element, automated_target_ids)),
        clip_count=len(clips),
        is_active=is_switched_on(track_element, "DeviceChain/Mixer/Speaker/Manual"),
        deactivated_clip_count=sum(1 for clip in clips if value_at(clip, "Disabled") == "true"),
        automations=tuple(summarize_track_automation(track_element)),
        color=_read_color(track_element),
        mixer=summarize_mixer(track_element, automated_target_ids),
        arrangement_clips=tuple(summarize_arrangement_clips(track_element)),
        notes=tuple(read_session_notes(track_element)),
    )


def _read_track_name(track_element: ElementTree.Element) -> str:
    user_name = value_at(track_element, "Name/UserName")
    effective_name = value_at(track_element, "Name/EffectiveName")
    return user_name or effective_name or "Untitled"


def _read_color(track_element: ElementTree.Element) -> str | None:
    for tag in _COLOR_XML_TAGS:
        color = value_at(track_element, tag)
        if color is not None:
            return color
    return None
