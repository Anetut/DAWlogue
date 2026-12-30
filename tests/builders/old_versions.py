"""Versions as older app versions kept them: with files in the history of a project inside this
one (before those were left out), which histories made then still hold."""

from dataclasses import replace
from datetime import timedelta

from redawnance.core.models.file_manifest import FileEntry, FileManifest
from redawnance.core.models.snapshot import Snapshot
from redawnance.services.project.project_repository import ProjectRepository

INNER_HISTORY_FILE = "Ideas/Song Project/.redawnance/state.json"


def add_version_with_inner_history(
    repository: ProjectRepository,
    like: Snapshot,
    label: str,
    entries: dict[str, FileEntry] | None = None,
    pending: dict[str, int] | None = None,
    minutes_later: int = 1,
) -> Snapshot:
    """`like`'s files plus `entries` and `pending` (paths of an inner project's history), kept
    as a new version after it, which becomes the head."""
    old_style = replace(
        like,
        snapshot_id=f"{like.snapshot_id}-old{minutes_later}",
        label=label,
        parent_id=like.snapshot_id,
        created_at=like.created_at + timedelta(minutes=minutes_later),
        manifest=FileManifest(
            {**like.manifest.entries, **(entries or {})},
            {**like.manifest.pending, **(pending or {})},
        ),
    )
    repository.add_snapshot(old_style)
    return old_style
