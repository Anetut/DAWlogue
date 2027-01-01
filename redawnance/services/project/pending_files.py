"""Store the files versions could not store yet, once the program that held them lets go.

Ableton keeps every recording and consolidated clip it wrote open until the set is closed, and
on Windows nothing else can read them meanwhile. A snapshot taken then records those files as
pending (FileManifest.pending) instead of failing. Every status check tries them again: a file
that can be read now is stored once and filled in on every version waiting for it.

What is stored is the file as it is when it becomes readable. That is the finished file: Live
writes the end of a recording and its header when it closes it, so a copy taken earlier would
have been incomplete anyway.
"""

from collections.abc import Iterable

from redawnance.core.history_record_rules import is_in_a_history_folder
from redawnance.core.models.file_manifest import FileEntry
from redawnance.errors import FileInUseError
from redawnance.services.project.disk_space import check_room
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.storage.blobs.file_hash_cache import FileStatus


def fill_in_pending_files(repository: ProjectRepository) -> tuple[str, ...]:
    """Store every pending file that can be read now; the ids of versions now complete (saves
    complete quietly), for the window to name."""
    snapshots = repository.history_graph().snapshots_newest_first
    waiting = [snapshot for snapshot in snapshots if _waiting_for(snapshot.manifest.pending)]
    if not waiting:
        return ()
    stored = _store_readable_files(
        repository, {path for s in waiting for path in _waiting_for(s.manifest.pending)}
    )
    completed: list[str] = []
    for snapshot in waiting:
        waited = _waiting_for(snapshot.manifest.pending)
        entries = {path: stored[path] for path in waited if path in stored}
        if entries:
            filled = repository.fill_in_pending_files(snapshot.snapshot_id, entries)
            if not _waiting_for(filled.manifest.pending) and not snapshot.is_save:
                completed.append(snapshot.snapshot_id)
    return tuple(completed)


def _waiting_for(pending: Iterable[str]) -> list[str]:
    """The pending files still to store: never one in the history of a project inside this one,
    which a version kept before those were left out may list (it belongs to that project)."""
    return [path for path in pending if not is_in_a_history_folder(path)]


def _store_readable_files(repository: ProjectRepository, paths: set[str]) -> dict[str, FileEntry]:
    blobs, cache = repository.store.blobs, repository.store.hash_cache
    readable = [path for path in paths if (repository.project_folder / path).is_file()]
    check_room(
        repository.store.root,
        sum((repository.project_folder / path).stat().st_size for path in readable),
    )
    stored: dict[str, FileEntry] = {}
    for path in sorted(paths):
        absolute = repository.project_folder / path
        if not absolute.is_file():
            continue  # deleted before it could be stored
        status = FileStatus.of(absolute)  # before reading, as the cache expects
        try:
            stored[path] = blobs.store_file(absolute)
        except FileInUseError:
            continue  # still held open: next time
        cache.remember(path, status, stored[path])
    cache.save()
    return stored
