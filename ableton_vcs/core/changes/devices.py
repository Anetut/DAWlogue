"""Describe device changes on one track: added, removed, settings changed, turned on or off."""

from ableton_vcs.core.changes.wording import names_missing_from
from ableton_vcs.core.models.project_summary import DeviceSummary, TrackSummary


def describe_device_changes(old: TrackSummary, new: TrackSummary, track_label: str) -> list[str]:
    old_names = [device.name for device in old.devices]
    new_names = [device.name for device in new.devices]
    lines = [f"{track_label}: added {name}" for name in names_missing_from(new_names, old_names)]
    lines += [f"{track_label}: removed {name}" for name in names_missing_from(old_names, new_names)]
    pairs = _pair_devices_by_name(old, new)
    for old_device, new_device in pairs:
        if old_device.settings_fingerprint != new_device.settings_fingerprint:
            lines.append(f"{track_label}: {new_device.name} settings changed")
    for old_device, new_device in pairs:
        if old_device.is_on != new_device.is_on:
            state = "on" if new_device.is_on else "off"
            lines.append(f"{track_label}: {new_device.name} turned {state}")
    return lines


def _pair_devices_by_name(
    old: TrackSummary, new: TrackSummary
) -> list[tuple[DeviceSummary, DeviceSummary]]:
    """Same-named devices are paired in order: the first EQ Eight with the first EQ Eight."""
    old_by_name: dict[str, list[DeviceSummary]] = {}
    for device in old.devices:
        old_by_name.setdefault(device.name, []).append(device)
    pairs = []
    for device in new.devices:
        unpaired_old_devices = old_by_name.get(device.name)
        if unpaired_old_devices:
            pairs.append((unpaired_old_devices.pop(0), device))
    return pairs
