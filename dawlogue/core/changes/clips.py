"""Describe clip changes on one track: consolidations, counts, moves, clip edits and MIDI notes.

Clips have no id that survives every save (Live 10 renumbers them), so clips are compared by what
they are: a clip whose position is new while an old position disappeared counts as moved.
Consolidated clips are described once and then left out of everything else.
"""

from collections import Counter
from collections.abc import Collection, Hashable, Iterable
from dataclasses import replace

from dawlogue.core.changes.consolidation import Consolidation, find_consolidations
from dawlogue.core.changes.wording import count, count_differences
from dawlogue.core.models.project_summary import ClipSummary, TrackSummary

# Clip edits, by the ClipSummary field that records them.
_CLIP_EDIT_NAME_BY_FIELD = {
    "gain": "gain",
    "transpose": "transpose",
    "warp_fingerprint": "warp markers",
}


def describe_clip_changes(
    old: TrackSummary, new: TrackSummary, track_label: str, rendered_sample_paths: Collection[str]
) -> list[str]:
    """`rendered_sample_paths`: the newer set's samples the DAW rendered itself (Consolidate)."""
    consolidations = find_consolidations(
        old.arrangement_clips, new.arrangement_clips, rendered_sample_paths
    )
    lines = [
        f"{track_label}: {count(len(consolidation.merged), 'clip')} consolidated into 1"
        for consolidation in consolidations
    ]
    old, new = _without_consolidated_clips(old, new, consolidations)
    if old.clip_count != new.clip_count:
        lines.append(f"{track_label}: clips {old.clip_count} → {new.clip_count}")
    if old.deactivated_clip_count != new.deactivated_clip_count:
        lines.append(
            f"{track_label}: deactivated clips "
            f"{old.deactivated_clip_count} → {new.deactivated_clip_count}"
        )
    moved = _count_replaced(_placements(old.arrangement_clips), _placements(new.arrangement_clips))
    if moved:
        lines.append(f"{track_label}: {count(moved, 'clip')} moved or resized")
    for field, edit_name in _CLIP_EDIT_NAME_BY_FIELD.items():
        edited = _count_replaced(
            _field_values(old.arrangement_clips, field), _field_values(new.arrangement_clips, field)
        )
        if edited:
            lines.append(f"{track_label}: {edit_name} changed on {count(edited, 'clip')}")
    lines += _describe_note_changes(old, new, track_label)
    return lines


def _without_consolidated_clips(
    old: TrackSummary, new: TrackSummary, consolidations: list[Consolidation]
) -> tuple[TrackSummary, TrackSummary]:
    """Both tracks as if the consolidated clips had never been there: nothing left to report."""
    merged = Counter(clip for consolidation in consolidations for clip in consolidation.merged)
    results = Counter(consolidation.result for consolidation in consolidations)
    return _without_clips(old, merged), _without_clips(new, results)


def _without_clips(track: TrackSummary, clips: Counter[ClipSummary]) -> TrackSummary:
    if not clips:
        return track
    remaining = list((Counter(track.arrangement_clips) - clips).elements())
    return replace(
        track,
        clip_count=track.clip_count - clips.total(),
        arrangement_clips=tuple(sorted(remaining, key=lambda c: (c.start_beat, c.end_beat))),
    )


def _describe_note_changes(old: TrackSummary, new: TrackSummary, track_label: str) -> list[str]:
    removed, added = count_differences(old.all_notes, new.all_notes)
    parts = []
    if added:
        parts.append(f"{added} added")
    if removed:
        parts.append(f"{removed} removed")
    return [f"{track_label}: notes {', '.join(parts)}"] if parts else []


def _placements(clips: Iterable[ClipSummary]) -> list[tuple[float, float]]:
    return [(clip.start_beat, clip.end_beat) for clip in clips]


def _field_values(clips: Iterable[ClipSummary], field: str) -> list[object]:
    """The field's value for each clip that has one (MIDI clips have no gain, for example)."""
    return [value for clip in clips if (value := getattr(clip, field)) is not None]


def _count_replaced[T: Hashable](old: Iterable[T], new: Iterable[T]) -> int:
    """Values that disappeared while others appeared: edits, not clips added or removed."""
    disappeared, appeared = count_differences(old, new)
    return min(disappeared, appeared)
