"""Describe track changes: tracks added, removed, renamed, recolored, switched on or off.

Changes on a track that exists in both versions are described by the modules for each part of a
track (devices, mixer, clips, automation), in that order.

Sets often reuse a name ("Left" and "Right" in several groups), so a name that is not unique gets
the track type, and a number in Live's top-to-bottom order when the type repeats too:
'Bass' (group), 'Bass' (MIDI 1), 'Bass' (MIDI 2).
"""

from collections import Counter
from collections.abc import Collection

from dawlogue.core.changes.automation import describe_automation_changes
from dawlogue.core.changes.clips import describe_clip_changes
from dawlogue.core.changes.devices import describe_device_changes
from dawlogue.core.changes.mixer import describe_mixer_changes
from dawlogue.core.models.project_summary import ProjectSummary, TrackKind, TrackSummary


def describe_track_changes(older: ProjectSummary, newer: ProjectSummary) -> list[str]:
    old_tracks = {track.track_id: track for track in older.tracks}
    new_tracks = {track.track_id: track for track in newer.tracks}
    lines = [
        f"Added {_describe_new_or_removed(track)}"
        for track_id, track in new_tracks.items()
        if track_id not in old_tracks
    ]
    lines += [
        f"Removed {_describe_new_or_removed(track)}"
        for track_id, track in old_tracks.items()
        if track_id not in new_tracks
    ]
    labels = _label_tracks(newer.tracks)
    # Sends follow the return tracks in the set's order: Send A feeds the first return track.
    return_labels = tuple(
        labels[track.track_id] for track in newer.tracks if track.kind is TrackKind.RETURN
    )
    for track_id, new_track in new_tracks.items():
        if track_id in old_tracks:
            old_track = old_tracks[track_id]
            lines += _describe_single_track_changes(
                old_track,
                new_track,
                labels[track_id],
                return_labels,
                newer.rendered_sample_paths,
            )
    return lines


def _label_tracks(tracks: tuple[TrackSummary, ...]) -> dict[str, str]:
    """Track id → how lines name it: "'Vox'", "'Bass' (group)" or "'Right' (audio 2)"."""
    name_counts = Counter(track.name for track in tracks)
    name_and_kind_counts = Counter((track.name, track.kind) for track in tracks)
    seen_name_and_kind: Counter[tuple[str, TrackKind]] = Counter()
    labels = {}
    for track in tracks:
        label = f"'{track.name}'"
        if name_counts[track.name] > 1:
            kind = _kind_name(track.kind)
            if name_and_kind_counts[track.name, track.kind] > 1:
                seen_name_and_kind[track.name, track.kind] += 1
                kind = f"{kind} {seen_name_and_kind[track.name, track.kind]}"
            label = f"{label} ({kind})"
        labels[track.track_id] = label
    return labels


def _describe_single_track_changes(
    old: TrackSummary,
    new: TrackSummary,
    track_label: str,
    return_labels: tuple[str, ...],
    rendered_sample_paths: Collection[str],
) -> list[str]:
    lines = []
    if old.name != new.name:
        lines.append(f"Renamed track '{old.name}' → '{new.name}'")
    if old.is_active != new.is_active:
        lines.append(f"{'Activated' if new.is_active else 'Deactivated'} track {track_label}")
    if old.color is not None and new.color is not None and old.color != new.color:
        lines.append(f"{track_label}: color changed")
    lines += describe_device_changes(old, new, track_label)
    lines += describe_mixer_changes(old, new, track_label, return_labels)
    lines += describe_clip_changes(old, new, track_label, rendered_sample_paths)
    lines += describe_automation_changes(old, new, track_label)
    return lines


def _describe_new_or_removed(track: TrackSummary) -> str:
    return f"{_kind_name(track.kind)} track '{track.name}'"


def _kind_name(kind: TrackKind) -> str:
    return "MIDI" if kind is TrackKind.MIDI else kind.value
