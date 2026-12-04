"""Describe track changes: tracks added, removed, renamed, recolored, switched on or off.

Changes on a track that exists in both versions are described by the modules for each part of a
track (devices, mixer, clips, automation), in that order.
"""

from ableton_vcs.core.changes.automation import describe_automation_changes
from ableton_vcs.core.changes.clips import describe_clip_changes
from ableton_vcs.core.changes.devices import describe_device_changes
from ableton_vcs.core.changes.mixer import describe_mixer_changes
from ableton_vcs.core.models.project_summary import ProjectSummary, TrackKind, TrackSummary


def describe_track_changes(older: ProjectSummary, newer: ProjectSummary) -> list[str]:
    old_tracks = {track.track_id: track for track in older.tracks}
    new_tracks = {track.track_id: track for track in newer.tracks}
    lines = [
        f"Added {_track_label(track)}"
        for track_id, track in new_tracks.items()
        if track_id not in old_tracks
    ]
    lines += [
        f"Removed {_track_label(track)}"
        for track_id, track in old_tracks.items()
        if track_id not in new_tracks
    ]
    for track_id, new_track in new_tracks.items():
        if track_id in old_tracks:
            lines += _describe_single_track_changes(old_tracks[track_id], new_track)
    return lines


def _describe_single_track_changes(old: TrackSummary, new: TrackSummary) -> list[str]:
    lines = []
    if old.name != new.name:
        lines.append(f"Renamed track '{old.name}' → '{new.name}'")
    if old.is_active != new.is_active:
        lines.append(f"{'Activated' if new.is_active else 'Deactivated'} track '{new.name}'")
    if old.color is not None and new.color is not None and old.color != new.color:
        lines.append(f"'{new.name}': color changed")
    lines += describe_device_changes(old, new)
    lines += describe_mixer_changes(old, new)
    lines += describe_clip_changes(old, new)
    lines += describe_automation_changes(old, new)
    return lines


def _track_label(track: TrackSummary) -> str:
    kind_name = "MIDI" if track.kind is TrackKind.MIDI else track.kind.value
    return f"{kind_name} track '{track.name}'"
