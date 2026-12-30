"""Read a track's arrangement clips: where each sits, its clip edits, sample and notes.

Arrangement clips live under <ArrangerAutomation>; session clips sit in clip slots and take-lane
clips (Live 12 comping) under <TakeLanes>, and neither has a place in the song.
"""

import xml.etree.ElementTree as ElementTree

from redawnance.core.models.project_summary import ClipSummary
from redawnance.daws.ableton.als.fingerprints import describe_without_ids, fingerprint
from redawnance.daws.ableton.als.parts.notes import fingerprint_played_notes, read_clip_notes
from redawnance.daws.ableton.als.parts.samples import read_clip_sample_path
from redawnance.daws.ableton.als.xml_values import float_at

_CLIP_XML_TAGS = ("AudioClip", "MidiClip")
_CENTS_PER_SEMITONE = 100


def summarize_arrangement_clips(track_element: ElementTree.Element) -> list[ClipSummary]:
    """The track's arrangement clips, in song order."""
    clips = [
        _summarize_clip(clip)
        for arrangement in track_element.iter("ArrangerAutomation")
        for tag in _CLIP_XML_TAGS
        for clip in arrangement.iter(tag)
    ]
    return sorted(clips, key=lambda clip: (clip.start_beat, clip.end_beat))


def _summarize_clip(clip: ElementTree.Element) -> ClipSummary:
    is_audio = clip.tag == "AudioClip"
    return ClipSummary(
        start_beat=float_at(clip, "CurrentStart") or 0.0,
        end_beat=float_at(clip, "CurrentEnd") or 0.0,
        gain=float_at(clip, "SampleVolume") if is_audio else None,
        transpose=_read_transpose(clip) if is_audio else None,
        warp_fingerprint=_fingerprint_warp_markers(clip) if is_audio else None,
        sample_path=read_clip_sample_path(clip) if is_audio else None,
        notes=() if is_audio else tuple(read_clip_notes(clip)),
        played_notes_fingerprint=None if is_audio else fingerprint_played_notes(clip),
    )


def _read_transpose(clip: ElementTree.Element) -> float | None:
    semitones = float_at(clip, "PitchCoarse")
    cents = float_at(clip, "PitchFine")
    if semitones is None and cents is None:
        return None
    return (semitones or 0.0) + (cents or 0.0) / _CENTS_PER_SEMITONE


def _fingerprint_warp_markers(clip: ElementTree.Element) -> str:
    markers = clip.find("WarpMarkers")
    marker_list = list(markers) if markers is not None else []
    return fingerprint(describe_without_ids(marker) for marker in marker_list)
