"""Free space in the history: remove stored files that no version needs any more.

That happens when a preview is replaced or removed, or a save was interrupted halfway. Everything
any version uses (its files and its preview) is kept. While a version's record cannot be read,
nothing is removed: it may need some of the stored files.
"""

from dataclasses import dataclass

from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.storage.blobs.blob_store import StoredFile


@dataclass(frozen=True, slots=True)
class CleanupPlan:
    unused_files: tuple[StoredFile, ...]
    stored_bytes: int  # everything in objects/ now
    unreadable_version_count: int  # > 0 blocks the cleanup

    @property
    def unused_bytes(self) -> int:
        return sum(stored_file.size_bytes for stored_file in self.unused_files)


@dataclass(frozen=True, slots=True)
class CleanupResult:
    removed_file_count: int
    freed_bytes: int


def plan_cleanup(repository: ProjectRepository) -> CleanupPlan:
    blobs = repository.store.blobs
    stored_blobs = blobs.list_blobs()
    leftovers = blobs.list_leftovers()
    needed = _blob_hashes_in_use(repository)
    unused_blobs = [blob for blob in stored_blobs if blob.blob_hash not in needed]
    return CleanupPlan(
        unused_files=(*unused_blobs, *leftovers),
        stored_bytes=sum(stored_file.size_bytes for stored_file in (*stored_blobs, *leftovers)),
        unreadable_version_count=len(repository.unreadable_snapshot_records),
    )


def clean_up(repository: ProjectRepository) -> CleanupResult:
    """Works the plan out again right before deleting: a plan shown earlier may be outdated."""
    plan = plan_cleanup(repository)
    if plan.unreadable_version_count:
        raise HistoryStoreError(
            "Nothing was removed: some versions could not be read, and they may still need "
            "stored files."
        )
    for stored_file in plan.unused_files:
        repository.store.blobs.remove(stored_file)
    return CleanupResult(len(plan.unused_files), plan.unused_bytes)


def _blob_hashes_in_use(repository: ProjectRepository) -> set[str]:
    in_use: set[str] = set()
    for snapshot in repository.history_graph().snapshots_newest_first:
        in_use.update(entry.blob_hash for entry in snapshot.manifest.entries.values())
        if snapshot.preview is not None:
            in_use.add(snapshot.preview.blob_hash)
    return in_use
