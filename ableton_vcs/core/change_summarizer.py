"""Compare two versions of a project and describe the differences in words."""

from ableton_vcs.core.models.change_summary import ChangeSummary
from ableton_vcs.core.models.file_manifest import FileChanges
from ableton_vcs.core.models.project_summary import ProjectSummary, TrackKind, TrackSummary


def summarize_changes(
    older: ProjectSummary | None,
    newer: ProjectSummary | None,
    file_changes: FileChanges,
) -> ChangeSummary:
    """Combine musical (from .als) and file-level differences into one summary."""
    lines: list[str] = []
    if older is not None and newer is not None:
        lines += _describe_tempo_change(older, newer)
        lines += _describe_time_signature_change(older, newer)
        lines += _describe_track_changes(older, newer)
        lines += _describe_sample_changes(older, newer)
    lines += _describe_file_changes(file_changes)
    return ChangeSummary(lines=tuple(lines))


def describe_initial_snapshot(summary: ProjectSummary | None, file_count: int) -> ChangeSummary:
    """Summary for a snapshot without a parent: describe the project as it is."""
    details = []
    if summary is not None:
        details.append(_count(summary.track_count, "track"))
        if summary.tempo_bpm is not None:
            details.append(f"{_format_bpm(summary.tempo_bpm)} BPM")
    details.append(_count(file_count, "file"))
    return ChangeSummary(lines=(f"First snapshot: {', '.join(details)}",))


def _describe_tempo_change(older: ProjectSummary, newer: ProjectSummary) -> list[str]:
    if older.tempo_bpm is None or newer.tempo_bpm is None or older.tempo_bpm == newer.tempo_bpm:
        return []
    return [f"Tempo {_format_bpm(older.tempo_bpm)} → {_format_bpm(newer.tempo_bpm)} BPM"]


def _describe_time_signature_change(older: ProjectSummary, newer: ProjectSummary) -> list[str]:
    if not older.time_signature or not newer.time_signature:
        return []
    if older.time_signature == newer.time_signature:
        return []
    return [f"Time signature {older.time_signature} → {newer.time_signature}"]


def _describe_track_changes(older: ProjectSummary, newer: ProjectSummary) -> list[str]:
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
    old_device_names = [device.name for device in old.devices]
    new_device_names = [device.name for device in new.devices]
    for name in _names_missing_from(new_device_names, old_device_names):
        lines.append(f"'{new.name}': added {name}")
    for name in _names_missing_from(old_device_names, new_device_names):
        lines.append(f"'{new.name}': removed {name}")
    for name in _plugins_with_changed_state(old, new):
        lines.append(f"'{new.name}': {name} settings changed")
    for name, is_on in _devices_switched(old, new):
        lines.append(f"'{new.name}': {name} turned {'on' if is_on else 'off'}")
    if old.clip_count != new.clip_count:
        lines.append(f"'{new.name}': clips {old.clip_count} → {new.clip_count}")
    if old.deactivated_clip_count != new.deactivated_clip_count:
        lines.append(
            f"'{new.name}': deactivated clips "
            f"{old.deactivated_clip_count} → {new.deactivated_clip_count}"
        )
    lines += _describe_automation_changes(old, new)
    return lines


def _describe_automation_changes(old: TrackSummary, new: TrackSummary) -> list[str]:
    """One line per kind of change, listing the parameters: "'Lead': automation changed: Pan"."""
    old_fingerprints = {
        lane.parameter_name: lane.breakpoints_fingerprint for lane in old.automations
    }
    new_fingerprints = {
        lane.parameter_name: lane.breakpoints_fingerprint for lane in new.automations
    }
    changes = {
        "added": [name for name in new_fingerprints if name not in old_fingerprints],
        "removed": [name for name in old_fingerprints if name not in new_fingerprints],
        "changed": [
            name
            for name, fingerprint in new_fingerprints.items()
            if name in old_fingerprints and old_fingerprints[name] != fingerprint
        ],
    }
    return [
        f"'{new.name}': automation {change}: {', '.join(names)}"
        for change, names in changes.items()
        if names
    ]


def _devices_switched(old: TrackSummary, new: TrackSummary) -> list[tuple[str, bool]]:
    """(device name, now on?) for devices whose power button changed.

    Devices with the same name are paired in order: the first EQ Eight with the first EQ Eight.
    """
    old_states_by_name: dict[str, list[bool]] = {}
    for device in old.devices:
        old_states_by_name.setdefault(device.name, []).append(device.is_on)
    switched = []
    for device in new.devices:
        old_states = old_states_by_name.get(device.name)
        if old_states and old_states.pop(0) != device.is_on:
            switched.append((device.name, device.is_on))
    return switched


def _plugins_with_changed_state(old: TrackSummary, new: TrackSummary) -> list[str]:
    old_fingerprints = {
        device.name: device.plugin_state_fingerprint for device in old.devices if device.is_plugin
    }
    return [
        device.name
        for device in new.devices
        if device.is_plugin
        and device.name in old_fingerprints
        and old_fingerprints[device.name] != device.plugin_state_fingerprint
    ]


def _describe_sample_changes(older: ProjectSummary, newer: ProjectSummary) -> list[str]:
    added_count = len(set(newer.sample_paths) - set(older.sample_paths))
    removed_count = len(set(older.sample_paths) - set(newer.sample_paths))
    lines = []
    if added_count:
        lines.append(f"{_count(added_count, 'new sample')} used")
    if removed_count:
        lines.append(f"{_count(removed_count, 'sample')} no longer used")
    return lines


def _describe_file_changes(changes: FileChanges) -> list[str]:
    parts = []
    if changes.added:
        parts.append(f"{len(changes.added)} added")
    if changes.modified:
        parts.append(f"{len(changes.modified)} modified")
    if changes.removed:
        parts.append(f"{len(changes.removed)} removed")
    return [f"Files: {', '.join(parts)}"] if parts else ["No file changes"]


def _names_missing_from(names: list[str], other_names: list[str]) -> list[str]:
    """Names in `names` that `other_names` lacks, respecting duplicates (two EQs vs one)."""
    remaining = list(other_names)
    missing = []
    for name in names:
        if name in remaining:
            remaining.remove(name)
        else:
            missing.append(name)
    return missing


def _track_label(track: TrackSummary) -> str:
    kind_name = "MIDI" if track.kind is TrackKind.MIDI else track.kind.value
    return f"{kind_name} track '{track.name}'"


def _format_bpm(bpm: float) -> str:
    return f"{bpm:g}"


def _count(amount: int, noun: str) -> str:
    return f"{amount} {noun}{'' if amount == 1 else 's'}"
