"""Discard changes: put the project folder back exactly as the snapshot it is on, without keeping
what changed as a save or a version (Restore keeps it first; this is for when you don't want it).

Nothing is deleted for good: each file that is overwritten goes to the Recycle Bin (Trash) first,
and so does each new file the user chose to remove. A file the version doesn't have is left alone
unless chosen: a new export or recording is rarely meant to go.
"""

from collections.abc import Callable, Collection
from dataclasses import dataclass
from pathlib import Path

from redawnance.errors import RedawnanceError
from redawnance.services.history.restore import can_be_changed, remove_empty_parent_folders
from redawnance.services.project.pending_files import fill_in_pending_files
from redawnance.services.project.project_paths import check_paths_stay_inside
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.texts import texts

MoveToTrash = Callable[[Path], None]  # raises RedawnanceError when nothing was moved

_MAXIMUM_NAMED_FILES = 3


@dataclass(frozen=True, slots=True)
class DiscardPlan:
    """What discarding would do, per project-relative path."""

    put_back: tuple[str, ...]  # changed since the snapshot: its content comes back
    brought_back: tuple[str, ...]  # deleted since the snapshot: it comes back
    new_files: tuple[str, ...]  # not in the snapshot: removed only when chosen

    @property
    def is_empty(self) -> bool:
        return not (self.put_back or self.brought_back or self.new_files)


@dataclass(frozen=True, slots=True)
class DiscardResult:
    put_back: tuple[str, ...]
    brought_back: tuple[str, ...]
    removed: tuple[str, ...]  # new files moved to the Recycle Bin
    # Could not go to the Recycle Bin: left exactly as they were (changes kept for those files).
    not_moved: tuple[str, ...]


def plan_discard(repository: ProjectRepository) -> DiscardPlan:
    head = repository.head_snapshot()
    if head is None:
        raise RedawnanceError(texts().restore.nothing_to_go_back_to)
    changes = repository.working_manifest().compare_to(repository.tracked(head.manifest))
    stored = head.manifest.entries  # a pending file has no stored content to bring back
    return DiscardPlan(
        put_back=tuple(path for path in changes.modified if path in stored),
        brought_back=tuple(path for path in changes.removed if path in stored),
        new_files=changes.added,
    )


def discard_changes(
    repository: ProjectRepository,
    move_to_trash: MoveToTrash,
    new_files_to_remove: Collection[str] = (),
) -> DiscardResult:
    """Worked out again first, so only what is still the case now is done. Stops before touching
    anything when a file it would change is held open by another program (the DAW)."""
    fill_in_pending_files(repository)
    head = repository.head_snapshot()
    plan = plan_discard(repository)
    if head is None:  # plan_discard has said so already
        raise RedawnanceError(texts().restore.nothing_to_go_back_to)
    removing = [path for path in plan.new_files if path in set(new_files_to_remove)]
    _check_files_can_be_changed(repository, [*plan.put_back, *removing])
    check_paths_stay_inside(
        repository.project_folder, [*plan.put_back, *plan.brought_back, *removing]
    )
    folder = repository.project_folder
    put_back, not_moved = [], []
    for path in plan.put_back:
        try:
            move_to_trash(folder / path)
        except RedawnanceError:
            not_moved.append(path)  # never overwritten without a copy in the Recycle Bin
            continue
        repository.store.blobs.copy_blob_to(head.manifest.entries[path].blob_hash, folder / path)
        put_back.append(path)
    for path in plan.brought_back:
        repository.store.blobs.copy_blob_to(head.manifest.entries[path].blob_hash, folder / path)
    removed = []
    for path in removing:
        try:
            move_to_trash(folder / path)
        except RedawnanceError:
            not_moved.append(path)
            continue
        remove_empty_parent_folders((folder / path).parent, stop_at=folder)
        removed.append(path)
    repository.working_manifest()  # refresh the hash cache with the files put back
    return DiscardResult(tuple(put_back), plan.brought_back, tuple(removed), tuple(not_moved))


def _check_files_can_be_changed(repository: ProjectRepository, paths: list[str]) -> None:
    blocked = [path for path in paths if not can_be_changed(repository.project_folder / path)]
    if not blocked:
        return
    restore_texts = texts().restore
    named = ", ".join(f"'{path}'" for path in blocked[:_MAXIMUM_NAMED_FILES])
    if len(blocked) > _MAXIMUM_NAMED_FILES:
        named += restore_texts.more_files(len(blocked) - _MAXIMUM_NAMED_FILES)
    raise RedawnanceError(restore_texts.discard_files_in_use(named, repository.daw.name))
