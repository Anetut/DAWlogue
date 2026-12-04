"""Describe automation changes on one track: lanes added, removed or with a changed curve."""

from ableton_vcs.core.models.project_summary import TrackSummary


def describe_automation_changes(
    old: TrackSummary, new: TrackSummary, track_label: str
) -> list[str]:
    """One line per kind of change, listing the parameters: "'Lead': automation changed: Pan"."""
    old_curves = {lane.parameter_name: lane.breakpoints_fingerprint for lane in old.automations}
    new_curves = {lane.parameter_name: lane.breakpoints_fingerprint for lane in new.automations}
    changes = {
        "added": [name for name in new_curves if name not in old_curves],
        "removed": [name for name in old_curves if name not in new_curves],
        "changed": [
            name
            for name, curve in new_curves.items()
            if name in old_curves and old_curves[name] != curve
        ],
    }
    return [
        f"{track_label}: automation {change}: {', '.join(names)}"
        for change, names in changes.items()
        if names
    ]
