"""Update this version: put the project folder's changes into the version it is on.

Instead of a new version, like `git commit --amend`. Only for a version nothing was saved from:
later versions describe what changed since it, and that would no longer be true. The version keeps
its name, note and preview; what changed is worked out again against the version before it. What
it held before is kept (Snapshot.previous_content), so the update can be undone, one step back.
"""

import dataclasses

from redawnance.core.models.snapshot import Snapshot, SnapshotContent
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import VersionUpdateError
from redawnance.services.history.change_description import describe_changes_since
from redawnance.services.history.snapshots import SnapshotCreation, store_working_files
from redawnance.services.project.external_samples import find_external_samples
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_project import WorkingProject
from redawnance.texts import texts


def why_head_cannot_be_updated(repository: ProjectRepository) -> str | None:
    """None when the version the project is on can be updated, else why not, for the user."""
    head = repository.head_snapshot()
    if head is None:
        return texts().history.no_version_to_update_yet
    if head.is_save:
        return texts().history.update_blocked_on_save
    if head.kind is SnapshotKind.STARTING_POINT:
        return texts().history.update_blocked_on_starting_point
    children = repository.history_graph().children_of(head.snapshot_id)
    if children:
        history = texts().history
        if all(child.is_save for child in children):
            return history.update_blocked_by_later_saves(head.label)
        return history.update_blocked_by_later_versions(head.label)
    return None


def update_head(repository: ProjectRepository) -> SnapshotCreation:
    """Store the project folder's files as the head's new content."""
    reason = why_head_cannot_be_updated(repository)
    head = repository.head_snapshot()
    if reason is not None or head is None:
        raise VersionUpdateError(reason or texts().history.no_version_to_update)
    files = repository.scan_working_files()
    working = WorkingProject.from_files(repository, files, store_working_files(repository, files))
    if working.manifest.compare_to(repository.tracked(head.manifest)).is_empty:
        raise VersionUpdateError(texts().history.nothing_changed_since(head.name_in_text))
    updated = dataclasses.replace(
        head,
        manifest=working.manifest,
        main_set_path=working.main_set_path,
        project_summary=working.set_summary,
        change_summary=describe_changes_since(
            repository.tracked_view(
                repository.history_graph().compared_to(SnapshotKind.VERSION, head.parent_id)
            ),
            working,
        ),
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
        raise VersionUpdateError(texts().history.not_updated(snapshot.label))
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
