"""Create snapshots of the working project."""

import secrets
from dataclasses import dataclass

from ableton_vcs.core.models.file_manifest import FileManifest
from ableton_vcs.core.models.snapshot import Snapshot
from ableton_vcs.core.version_label import suggest_next_version_label, validate_version_label
from ableton_vcs.services.change_description import describe_changes_since_head
from ableton_vcs.services.external_samples import find_external_samples
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.project.project_scanner import ScannedFile
from ableton_vcs.services.project.working_project import WorkingProject

_SNAPSHOT_ID_RANDOM_BYTES = 3


@dataclass(frozen=True, slots=True)
class SnapshotCreation:
    snapshot: Snapshot
    # Samples the set uses that live outside the project folder, so they were not saved.
    external_sample_paths: tuple[str, ...]


def suggest_next_label(repository: ProjectRepository) -> str:
    head = repository.head_snapshot()
    return suggest_next_version_label(
        head.label if head else None, repository.history_graph().all_labels()
    )


def create_snapshot(
    repository: ProjectRepository, label: str, note: str, is_automatic: bool = False
) -> SnapshotCreation:
    """Store every project file (new content only) and record a snapshot on top of the head."""
    clean_label = validate_version_label(label, repository.history_graph().all_labels())
    files = repository.scan_working_files()
    working = WorkingProject.from_files(
        repository.project_folder, files, _store_files(repository, files)
    )
    created_at = repository.now()
    snapshot = Snapshot(
        snapshot_id=f"{created_at:%Y%m%dT%H%M%S}-{secrets.token_hex(_SNAPSHOT_ID_RANDOM_BYTES)}",
        label=clean_label,
        note=note.strip(),
        created_at=created_at,
        parent_id=repository.state.head_snapshot_id,
        manifest=working.manifest,
        main_set_path=working.main_set_path,
        project_summary=working.set_summary,
        change_summary=describe_changes_since_head(repository, working),
        is_automatic=is_automatic,
    )
    repository.add_snapshot(snapshot)
    return SnapshotCreation(snapshot, find_external_samples(working.folder, working.set_summary))


def _store_files(repository: ProjectRepository, scanned_files: list[ScannedFile]) -> FileManifest:
    """Copy files into the blob store, skipping any whose content is already stored."""
    cache, blobs = repository.store.hash_cache, repository.store.blobs
    entries = {}
    for file in scanned_files:
        entry = cache.lookup(file.relative_path, file.status)
        if entry is None or not blobs.has_blob(entry.blob_hash):
            entry = blobs.store_file(file.absolute_path)
            cache.remember(file.relative_path, file.status, entry)
        entries[file.relative_path] = entry
    cache.save()
    return FileManifest(entries)
