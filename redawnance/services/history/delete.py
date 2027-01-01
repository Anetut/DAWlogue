"""Delete a version from the history: keeping the versions saved after it, or with them.

Keeping them: the versions that came from it are attached to the version it came from, and what
changed is worked out again against that one, so their summaries stay true. If it started a named
branch, the name moves to the version that now starts it.
With them: it goes with everything saved from it, on every branch that grew out of it.
The version the project is on is never deleted. Files only the deleted versions used are then
removed (see cleanup.py).

Saves are deleted the same way. The plan lists what comes after the snapshot, with each one's
kind; whoever shows it names the versions and counts the saves (they have no names). Deleting a
version also updates the versions that described their changes against it across saves
(HistoryGraph.compared_to).

Several at once (delete mode): each is deleted keeping what came after it, newest first, so what
came after a run of them follows on from whatever is left before it; the files go in one clean-up
at the end. The version the project is on can't be among them.
"""

import dataclasses
from collections.abc import Collection
from dataclasses import dataclass

from redawnance.core.models.snapshot import Snapshot
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import HistoryStoreError, SnapshotNotFoundError
from redawnance.services.history.change_description import describe_snapshot_changes
from redawnance.services.history.cleanup import clean_up
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.texts import texts


@dataclass(frozen=True, slots=True)
class DeletionPlan:
    label: str  # empty for a save
    kind: SnapshotKind
    later: tuple[Snapshot, ...]  # what was saved or kept directly after it, oldest first
    parent: Snapshot | None  # where they follow on from when kept (None: a start, or a save)
    freed_bytes: int  # deleting only this version: files no other version or preview uses
    is_current: bool  # the version the project is on: can't be deleted
    all_later: tuple[Snapshot, ...]  # everything that came from it, newest first
    freed_bytes_with_later: int  # deleting it with everything that came from it
    later_include_current: bool  # the project is on one of them: they can't all go


@dataclass(frozen=True, slots=True)
class SelectionDeletionPlan:
    freed_bytes: int  # files and previews no snapshot left over uses
    includes_current: bool  # the version the project is on is among them: none can go


@dataclass(frozen=True, slots=True)
class DeletionResult:
    label: str
    deleted_count: int
    freed_bytes: int


def plan_deletion(repository: ProjectRepository, snapshot_id: str) -> DeletionPlan:
    snapshot = repository.get_snapshot(snapshot_id)
    parent = _parent_of(repository, snapshot)
    descendants = _descendants_of(repository, snapshot_id)
    head_id = repository.state.head_snapshot_id
    children = _children_of(repository, snapshot_id)
    return DeletionPlan(
        label=snapshot.label,
        kind=snapshot.kind,
        later=tuple(children),
        parent=parent if parent and not parent.is_save else None,
        freed_bytes=_bytes_only_used_by(repository, {snapshot_id}),
        is_current=head_id == snapshot_id,
        all_later=tuple(descendants),
        freed_bytes_with_later=_bytes_only_used_by(
            repository, {snapshot_id, *(d.snapshot_id for d in descendants)}
        ),
        later_include_current=any(d.snapshot_id == head_id for d in descendants),
    )


def delete_version(
    repository: ProjectRepository, snapshot_id: str, with_later_versions: bool = False
) -> DeletionResult:
    plan = plan_deletion(repository, snapshot_id)
    if plan.is_current or (with_later_versions and plan.later_include_current):
        history = texts().history
        raise HistoryStoreError(
            history.current_version_cannot_be_deleted
            if plan.is_current
            else history.current_version_among_them
        )
    if with_later_versions:
        doomed = [*_descendants_of(repository, snapshot_id), repository.get_snapshot(snapshot_id)]
        # Newest first: if this stops halfway, what is left is still a whole history.
        for snapshot in doomed:
            repository.remove_snapshot(snapshot.snapshot_id, branch_now_starts_at=None)
        deleted_count = len(doomed)
    else:
        _delete_keeping_later_versions(repository, snapshot_id)
        deleted_count = 1
    freed_bytes = 0 if repository.unreadable_snapshot_records else clean_up(repository).freed_bytes
    return DeletionResult(plan.label, deleted_count, freed_bytes)


def plan_deleting_selection(
    repository: ProjectRepository, snapshot_ids: Collection[str]
) -> SelectionDeletionPlan:
    ids = _known_ids(repository, snapshot_ids)
    return SelectionDeletionPlan(
        freed_bytes=_bytes_only_used_by(repository, ids),
        includes_current=repository.state.head_snapshot_id in ids,
    )


def delete_selection(
    repository: ProjectRepository, snapshot_ids: Collection[str]
) -> DeletionResult:
    """Delete the snapshots, keeping everything saved after them that is not among them."""
    ids = _known_ids(repository, snapshot_ids)
    if repository.state.head_snapshot_id in ids:
        raise HistoryStoreError(texts().history.current_version_among_them)
    # Newest first: each one goes like a single delete, so if this stops halfway, the history is
    # still whole, and what is left of the selection can be deleted again.
    doomed = [s for s in repository.history_graph().snapshots_newest_first if s.snapshot_id in ids]
    for snapshot in doomed:
        _delete_keeping_later_versions(repository, snapshot.snapshot_id)
    freed_bytes = 0 if repository.unreadable_snapshot_records else clean_up(repository).freed_bytes
    return DeletionResult("", len(doomed), freed_bytes)


def _known_ids(repository: ProjectRepository, snapshot_ids: Collection[str]) -> set[str]:
    """The ids as a set; SnapshotNotFoundError for one the history doesn't have."""
    for snapshot_id in snapshot_ids:
        repository.get_snapshot(snapshot_id)
    return set(snapshot_ids)


def _delete_keeping_later_versions(repository: ProjectRepository, snapshot_id: str) -> None:
    snapshot = repository.get_snapshot(snapshot_id)
    parent = _parent_of(repository, snapshot)
    parent_id = parent.snapshot_id if parent else None
    children = _children_of(repository, snapshot_id)
    dependents = (
        [] if snapshot.is_save else _versions_compared_across_saves(repository, snapshot_id)
    )
    # Children first: if this stops halfway, the history is still whole (the version is a leaf).
    for child in children:
        base = repository.history_graph().compared_to(child.kind, parent_id)
        repository.update_snapshot_metadata(
            dataclasses.replace(
                child,
                parent_id=parent_id,
                change_summary=describe_snapshot_changes(repository, base, child),
            )
        )
    new_base = repository.history_graph().nearest_version(parent_id)
    for dependent in dependents:
        repository.update_snapshot_metadata(
            dataclasses.replace(
                dependent,
                change_summary=describe_snapshot_changes(repository, new_base, dependent),
            )
        )
    branch_start = (
        repository.history_graph().branch_of(children[0].snapshot_id).branch_id
        if children
        else None
    )
    repository.remove_snapshot(snapshot_id, branch_start)


def _versions_compared_across_saves(
    repository: ProjectRepository, snapshot_id: str
) -> list[Snapshot]:
    """Versions after saves that came from the version: they describe their changes against it."""
    graph = repository.history_graph()
    return [
        descendant
        for descendant in _descendants_of(repository, snapshot_id)
        if not descendant.is_save
        and descendant.parent_id != snapshot_id
        and (base := graph.nearest_version(descendant.parent_id)) is not None
        and base.snapshot_id == snapshot_id
    ]


def _descendants_of(repository: ProjectRepository, snapshot_id: str) -> list[Snapshot]:
    """Everything saved from it, directly or not, newest first."""
    found: set[str] = {snapshot_id}
    descendants: list[Snapshot] = []
    for snapshot in reversed(repository.history_graph().snapshots_newest_first):  # oldest first
        if snapshot.parent_id in found:
            found.add(snapshot.snapshot_id)
            descendants.append(snapshot)
    return list(reversed(descendants))


def _children_of(repository: ProjectRepository, snapshot_id: str) -> list[Snapshot]:
    """Oldest first, as the history graph orders them."""
    return [
        snapshot
        for snapshot in reversed(repository.history_graph().snapshots_newest_first)
        if snapshot.parent_id == snapshot_id
    ]


def _parent_of(repository: ProjectRepository, snapshot: Snapshot) -> Snapshot | None:
    """None for the first version, and for a parent whose record could not be read."""
    if snapshot.parent_id is None:
        return None
    try:
        return repository.get_snapshot(snapshot.parent_id)
    except SnapshotNotFoundError:
        return None


def _bytes_only_used_by(repository: ProjectRepository, snapshot_ids: Collection[str]) -> int:
    """Files (and previews) the given versions use that no other version needs."""
    used_elsewhere: set[str] = set()
    deleted: list[Snapshot] = []
    for snapshot in repository.history_graph().snapshots_newest_first:
        if snapshot.snapshot_id in snapshot_ids:
            deleted.append(snapshot)
            continue
        used_elsewhere.update(snapshot.stored_blob_hashes)
    only_there: dict[str, int] = {}
    for snapshot in deleted:
        manifests = [snapshot.manifest]
        if snapshot.previous_content is not None:
            manifests.append(snapshot.previous_content.manifest)
        for entry in (entry for manifest in manifests for entry in manifest.entries.values()):
            if entry.blob_hash not in used_elsewhere:
                only_there[entry.blob_hash] = entry.size_bytes
        preview = snapshot.preview
        if preview is not None and preview.blob_hash not in used_elsewhere:
            path = repository.store.blobs.blob_path(preview.blob_hash)
            only_there[preview.blob_hash] = path.stat().st_size if path.is_file() else 0
    return sum(only_there.values())
