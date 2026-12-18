"""Describe track changes: tracks added or removed, then each changed track in its own group.

A track's group holds what changed on it: renamed, recolored, switched on or off, then what the
modules for each part of a track (devices, mixer, clips, automation) report, in that order. The
group's title names the track once, instead of every line repeating it.

Sets often reuse a name ("Left" and "Right" in several groups), so a name that is not unique gets
the track type, and a number in Live's top-to-bottom order when the type repeats too:
Bass (group), Bass (MIDI 1), Bass (MIDI 2).
"""

from collections import Counter
from collections.abc import Collection

from dawlogue.core.changes.automation import describe_automation_changes
from dawlogue.core.changes.clips import describe_clip_changes
from dawlogue.core.changes.devices import describe_device_changes
from dawlogue.core.changes.mixer import describe_mixer_changes
from dawlogue.core.models.change_summary import ChangeGroup, ChangeGroupKind
from dawlogue.core.models.project_summary import ProjectSummary, TrackKind, TrackSummary

TRACKS_GROUP_TITLE = "Tracks"


def describe_track_changes(older: ProjectSummary, newer: ProjectSummary) -> list[ChangeGroup]:
    """The tracks added or removed, then one group per track that changed, in the set's order."""
    old_tracks = {track.track_id: track for track in older.tracks}
    new_tracks = {track.track_id: track for track in newer.tracks}
    added_or_removed = [
        f"Added {_describe_new_or_removed(track)}"
        for track_id, track in new_tracks.items()
        if track_id not in old_tracks
    ]
    added_or_removed += [
        f"Removed {_describe_new_or_removed(track)}"
        for track_id, track in old_tracks.items()
        if track_id not in new_tracks
    ]
    groups = []
    if added_or_removed:
        groups.append(
            ChangeGroup(ChangeGroupKind.TRACKS, TRACKS_GROUP_TITLE, tuple(added_or_removed))
        )
    names = _name_tracks(newer.tracks)
    # Sends follow the return tracks in the set's order: Send A feeds the first return track.
    return_labels = tuple(
        f"'{names[track.track_id]}'" for track in newer.tracks if track.kind is TrackKind.RETURN
    )
    for track_id, new_track in new_tracks.items():
        if track_id not in old_tracks:
            continue
        lines = _describe_single_track_changes(
            old_tracks[track_id], new_track, return_labels, newer.rendered_sample_paths
        )
        if lines:
            groups.append(ChangeGroup(ChangeGroupKind.TRACK, names[track_id], tuple(lines)))
    return groups


def _name_tracks(tracks: tuple[TrackSummary, ...]) -> dict[str, str]:
    """Track id → how it is named: "Vox", "Bass (group)" or "Right (audio 2)"."""
    name_counts = Counter(track.name for track in tracks)
    name_and_kind_counts = Counter((track.name, track.kind) for track in tracks)
    seen_name_and_kind: Counter[tuple[str, TrackKind]] = Counter()
    names = {}
    for track in tracks:
        name = track.name
        if name_counts[track.name] > 1:
            kind = _kind_name(track.kind)
            if name_and_kind_counts[track.name, track.kind] > 1:
                seen_name_and_kind[track.name, track.kind] += 1
                kind = f"{kind} {seen_name_and_kind[track.name, track.kind]}"
            name = f"{name} ({kind})"
        names[track.track_id] = name
    return names


def _describe_single_track_changes(
    old: TrackSummary,
    new: TrackSummary,
    return_labels: tuple[str, ...],
    rendered_sample_paths: Collection[str],
) -> list[str]:
    lines = []
    if old.name != new.name:
        lines.append(f"Renamed from '{old.name}'")
    if old.is_active != new.is_active:
        lines.append("Activated" if new.is_active else "Deactivated")
    if old.color is not None and new.color is not None and old.color != new.color:
        lines.append("Color changed")
    lines += describe_device_changes(old, new)
    lines += describe_mixer_changes(old, new, return_labels)
    lines += describe_clip_changes(old, new, rendered_sample_paths)
    lines += describe_automation_changes(old, new)
    return lines


def _describe_new_or_removed(track: TrackSummary) -> str:
    return f"{_kind_name(track.kind)} track '{track.name}'"


def _kind_name(kind: TrackKind) -> str:
    return "MIDI" if kind is TrackKind.MIDI else kind.value
