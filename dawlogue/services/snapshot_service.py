"""Create snapshots of the working project: versions the user names, and saves kept by itself."""

import dataclasses
import secrets
from dataclasses import dataclass

from dawlogue.core.models.file_manifest import FileManifest
from dawlogue.core.models.snapshot import Snapshot
from dawlogue.core.models.snapshot_kind import SnapshotKind
from dawlogue.core.version_label import suggest_next_version_label, validate_version_label
from dawlogue.errors import FileInUseError
from dawlogue.services.change_description import (
    describe_changes_since_head,
    describe_snapshot_changes,
)
from dawlogue.services.external_samples import find_external_samples
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.project.project_scanner import ScannedFile
from dawlogue.services.project.working_project import WorkingProject

_SNAPSHOT_ID_RANDOM_BYTES = 3


@dataclass(frozen=True, slots=True)
class SnapshotCreation:
    snapshot: Snapshot
    # Samples the set uses that live outside the project folder, so they were not saved.
    external_sample_paths: tuple[str, ...]


def suggest_next_label(repository: ProjectRepository) -> str:
    """After the version the project is on, or the version its saves came from. After the
    starting point comes the first numbered version, v1.0, not "Starting point.1"."""
    graph = repository.history_graph()
    version = graph.nearest_version(repository.state.head_snapshot_id)
    after = version.label if version and version.kind is not SnapshotKind.STARTING_POINT else None
    return suggest_next_version_label(after, graph.all_labels())


def create_snapshot(
    repository: ProjectRepository,
    label: str,
    note: str,
    kind: SnapshotKind = SnapshotKind.VERSION,
) -> SnapshotCreation:
    """Store every project file (new content only) and record a version on top of the head.

    When the project folder is exactly the save the project is on, and nothing follows that save,
    the save itself becomes the version: no copy of it is kept next to it.
    """
    clean_label = validate_version_label(label, repository.history_graph().all_labels())
    head = repository.head_snapshot()
    if head is not None and head.is_save and _is_unchanged_tip(repository, head):
        return _name_save(repository, head, clean_label, note)
    return _record_snapshot(repository, clean_label, note, kind)


def create_save(repository: ProjectRepository, note: str = "") -> SnapshotCreation:
    """Keep the project as it is now as a save on top of the head (see auto_save.py)."""
    return _record_snapshot(repository, "", note, SnapshotKind.SAVE)


def create_starting_point(repository: ProjectRepository) -> SnapshotCreation:
    """The first snapshot of a history, taken when the app first opens the project. It has no
    label or note: each side names and describes it by its kind, in the app's language."""
    return _record_snapshot(repository, "", "", SnapshotKind.STARTING_POINT)


def store_working_files(
    repository: ProjectRepository, scanned_files: list[ScannedFile]
) -> FileManifest:
    """Copy files into the blob store, skipping any whose content is already stored. A file
    another program holds open is pending: its content is stored once it can be read."""
    cache, blobs = repository.store.hash_cache, repository.store.blobs
    entries = {}
    pending = {}
    for file in scanned_files:
        entry = cache.lookup(file.relative_path, file.status)
        if entry is None or not blobs.has_blob(entry.blob_hash):
            try:
                entry = blobs.store_file(file.absolute_path)
            except FileInUseError:
                pending[file.relative_path] = file.status.size_bytes
                continue
            cache.remember(file.relative_path, file.status, entry)
        entries[file.relative_path] = entry
    cache.save()
    return FileManifest(entries, pending)


def _record_snapshot(
    repository: ProjectRepository, label: str, note: str, kind: SnapshotKind
) -> SnapshotCreation:
    files = repository.scan_working_files()
    working = WorkingProject.from_files(repository, files, store_working_files(repository, files))
    created_at = repository.now()
    snapshot = Snapshot(
        snapshot_id=f"{created_at:%Y%m%dT%H%M%S}-{secrets.token_hex(_SNAPSHOT_ID_RANDOM_BYTES)}",
        label=label,
        note=note.strip(),
        created_at=created_at,
        parent_id=repository.state.head_snapshot_id,
        manifest=working.manifest,
        main_set_path=working.main_set_path,
        project_summary=working.set_summary,
        change_summary=describe_changes_since_head(repository, working, kind),
        kind=kind,
    )
    repository.add_snapshot(snapshot)
    return SnapshotCreation(snapshot, find_external_samples(working.folder, working.set_summary))


def _is_unchanged_tip(repository: ProjectRepository, head: Snapshot) -> bool:
    """Nothing was saved from it, and the project folder still holds exactly its files."""
    if repository.history_graph().children_of(head.snapshot_id):
        return False
    return repository.working_manifest().compare_to(head.manifest).is_empty


def _name_save(
    repository: ProjectRepository, save: Snapshot, label: str, note: str
) -> SnapshotCreation:
    """The save becomes a version: it gets the name and note, and now describes everything that
    changed since the version before it."""
    base = repository.history_graph().compared_to(SnapshotKind.VERSION, save.parent_id)
    named = dataclasses.replace(
        save,
        label=label,
        note=note.strip(),
        kind=SnapshotKind.VERSION,
        change_summary=describe_snapshot_changes(repository, base, save),
    )
    repository.update_snapshot_metadata(named)
    return SnapshotCreation(
        named, find_external_samples(repository.project_folder, named.project_summary)
    )
