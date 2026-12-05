"""Recognise Live's Consolidate (Ctrl+J): several clips on a track replaced by one.

Without this, consolidating reads as clips removed, a clip resized, new warp markers, a new sample
and, for MIDI, notes removed and added, although nothing sounds different.

A clip that took the place of two or more vanished clips, covering all of them, counts as their
consolidation only with proof:
- audio: it plays a sample from Live's "Samples/Processed/Consolidate" folder;
- MIDI: the notes it plays, at song positions, are exactly the notes the old clips played.
"""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

from ableton_vcs.core.models.project_summary import ClipSummary
from ableton_vcs.core.note_set_fingerprint import combine_note_set_fingerprints

_CONSOLIDATE_FOLDER = "samples/processed/consolidate/"
_MINIMUM_MERGED_CLIPS = 2


@dataclass(frozen=True, slots=True)
class Consolidation:
    merged: tuple[ClipSummary, ...]  # the clips that were consolidated, in song order
    result: ClipSummary


def is_consolidated_sample(sample_path: str) -> bool:
    """A sample Live rendered with Consolidate (in this project or, absolute, in another one)."""
    return _CONSOLIDATE_FOLDER in sample_path.replace("\\", "/").lower()


def find_consolidations(
    old_clips: Iterable[ClipSummary], new_clips: Iterable[ClipSummary]
) -> list[Consolidation]:
    old_counts, new_counts = Counter(old_clips), Counter(new_clips)
    vanished = sorted((old_counts - new_counts).elements(), key=_song_order)
    consolidations = []
    for result in sorted((new_counts - old_counts).elements(), key=_song_order):
        covered = [clip for clip in vanished if _covers(result, clip)]
        if len(covered) >= _MINIMUM_MERGED_CLIPS and _is_proven(covered, result):
            consolidations.append(Consolidation(tuple(covered), result))
            for clip in covered:
                vanished.remove(clip)
    return consolidations


def _is_proven(merged: list[ClipSummary], result: ClipSummary) -> bool:
    if result.sample_path is not None:
        return is_consolidated_sample(result.sample_path)
    played_by_merged = [clip.played_notes_fingerprint for clip in merged]
    if result.played_notes_fingerprint is None or None in played_by_merged:
        return False  # not MIDI, or recorded by an older version of the app
    return (
        combine_note_set_fingerprints(
            fingerprint for fingerprint in played_by_merged if fingerprint is not None
        )
        == result.played_notes_fingerprint
    )


def _covers(outer: ClipSummary, inner: ClipSummary) -> bool:
    return outer.start_beat <= inner.start_beat and inner.end_beat <= outer.end_beat


def _song_order(clip: ClipSummary) -> tuple[float, float]:
    return (clip.start_beat, clip.end_beat)
