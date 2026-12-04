"""Describe locator (arrangement marker) changes: added, removed, renamed, moved."""

from ableton_vcs.core.changes.wording import format_bar
from ableton_vcs.core.models.project_summary import ProjectSummary


def describe_locator_changes(older: ProjectSummary, newer: ProjectSummary) -> list[str]:
    old_locators = {locator.locator_id: locator for locator in older.locators}
    new_locators = {locator.locator_id: locator for locator in newer.locators}
    signature = newer.time_signature
    lines = [
        f"Locator '{locator.name}' added at {format_bar(locator.time_beats, signature)}"
        for locator_id, locator in new_locators.items()
        if locator_id not in old_locators
    ]
    lines += [
        f"Locator '{locator.name}' removed"
        for locator_id, locator in old_locators.items()
        if locator_id not in new_locators
    ]
    for locator_id, new in new_locators.items():
        old = old_locators.get(locator_id)
        if old is None:
            continue
        if old.name != new.name:
            lines.append(f"Locator '{old.name}' renamed to '{new.name}'")
        old_bar = format_bar(old.time_beats, older.time_signature)
        new_bar = format_bar(new.time_beats, signature)
        if old.time_beats != new.time_beats:
            lines.append(f"Locator '{new.name}' moved from {old_bar} to {new_bar}")
    return lines
