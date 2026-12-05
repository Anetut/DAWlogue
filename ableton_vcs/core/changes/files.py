"""Describe file-level changes: how many project files were added, modified and removed."""

from ableton_vcs.core.models.file_manifest import FileChanges


def describe_file_changes(changes: FileChanges) -> list[str]:
    parts = []
    if changes.added:
        parts.append(f"{len(changes.added)} added")
    if changes.modified:
        parts.append(f"{len(changes.modified)} modified")
    if changes.removed:
        parts.append(f"{len(changes.removed)} removed")
    return [f"Files: {', '.join(parts)}"] if parts else ["No file changes"]
