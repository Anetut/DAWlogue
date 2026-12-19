"""Update this version: put the project folder's changes into the version it is on.

Instead of a new version, like `git commit --amend`. Only for a version nothing was saved from:
later versions describe what changed since it, and that would no longer be true. The version keeps
its name, note and preview; what changed is worked out again against the version before it. What
it held before is kept (Snapshot.previous_content), so the update can be undone, one step back.
"""

import dataclasses

from dawlogue.core.models.snapshot import Snapshot, SnapshotContent
from dawlogue.errors import VersionUpdateError
from dawlogue.services.change_description import describe_changes_since
from dawlogue.services.external_samples import find_external_samples
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.project.working_project import WorkingProject
from dawlogue.services.snapshot_service import SnapshotCreation, store_working_files


def why_head_cannot_be_updated(repository: ProjectRepository) -> str | None:
    """None when the version the project is on can be updated, else why not, for the user."""
    head = repository.head_snapshot()
    if head is None:
        return "There is no version to update yet: save the first one."
    if repository.history_graph().children_of(head.snapshot_id):
        return f"Versions were saved after {head.label}, so it can't change: save a new version."
    return None


def update_head(repository: ProjectRepository) -> SnapshotCreation:
    """Store the project folder's files as the head's new content."""
    reason = why_head_cannot_be_updated(repository)
    head = repository.head_snapshot()
    if reason is not None or head is None:
        raise VersionUpdateError(reason or "There is no version to update yet.")
    files = repository.scan_working_files()
    working = WorkingProject.from_files(repository, files, store_working_files(repository, files))
    if working.manifest.compare_to(head.manifest).is_empty:
        raise VersionUpdateError(f"Nothing changed on disk since {head.label}.")
    updated = dataclasses.replace(
        head,
        manifest=working.manifest,
        main_set_path=working.main_set_path,
        project_summary=working.set_summary,
        change_summary=describe_changes_since(_parent_of(repository, head), working),
        updated_at=repository.now(),
        previous_content=_content_of(head),
    )
    repository.update_snapshot_content(updated)
    return SnapshotCreation(updated, find_external_samples(working.folder, working.set_summary))


def undo_update(repository: ProjectRepository, snapshot_id: str) -> Snapshot:
    """Give the version back what it held before its last update. The project folder stays."""
    snapshot = repository.get_snapshot(snapshot_id)
    previous = snapshot.previous_content
    if previous is None:
        raise VersionUpdateError(f"{snapshot.label} was not updated, so there is nothing to undo.")
    restored = dataclasses.replace(
        snapshot,
        manifest=previous.manifest,
        main_set_path=previous.main_set_path,
        project_summary=previous.project_summary,
        change_summary=previous.change_summary,
        updated_at=None,
        previous_content=None,
    )
    repository.update_snapshot_content(restored)
    return restored


def _content_of(snapshot: Snapshot) -> SnapshotContent:
    return SnapshotContent(
        snapshot.manifest, snapshot.main_set_path, snapshot.project_summary, snapshot.change_summary
    )


def _parent_of(repository: ProjectRepository, snapshot: Snapshot) -> Snapshot | None:
    """None for a first version, and for a parent whose record could not be read."""
    if snapshot.parent_id is None:
        return None
    graph = repository.history_graph()
    return next(
        (s for s in graph.snapshots_newest_first if s.snapshot_id == snapshot.parent_id), None
    )
