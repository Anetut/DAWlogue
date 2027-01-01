"""Create snapshots of the working project: versions the user names, and saves kept by itself."""

import dataclasses
import secrets
from dataclasses import dataclass

from redawnance.core.history_graph import HistoryGraph
from redawnance.core.models.file_manifest import FileManifest
from redawnance.core.models.snapshot import Snapshot
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.core.version_label import suggest_next_version_label, validate_version_label
from redawnance.errors import FileInUseError, HistoryStoreError
from redawnance.services.history.change_description import (
    describe_changes_since_head,
    describe_snapshot_changes,
)
from redawnance.services.project.disk_space import check_room
from redawnance.services.project.external_samples import find_external_samples
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.project_scanner import ScannedFile, is_gone
from redawnance.services.project.working_project import WorkingProject
from redawnance.texts import texts

_SNAPSHOT_ID_RANDOM_BYTES = 3


@dataclass(frozen=True, slots=True)
class SnapshotCreation:
    snapshot: Snapshot
    # Samples the set uses that live outside the project folder, so they were not saved.
    external_sample_paths: tuple[str, ...]


def suggest_next_label(repository: ProjectRepository) -> str:
    """After the version the project is on, or the version its saves came from. After the
    starting point comes the first numbered version, v1.0, not "Starting point.1"."""
    return _suggest_label_after(repository.history_graph(), repository.state.head_snapshot_id)


def suggest_label_for_save(repository: ProjectRepository, snapshot_id: str) -> str:
    """The name a save would get as a version: the one after the version it came from."""
    save = repository.get_snapshot(snapshot_id)
    return _suggest_label_after(repository.history_graph(), save.parent_id)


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


def name_save_as_version(
    repository: ProjectRepository, snapshot_id: str, label: str, note: str
) -> SnapshotCreation:
    """Any save becomes a version, with the same files: nothing is stored again."""
    save = repository.get_snapshot(snapshot_id)
    if not save.is_save:
        raise HistoryStoreError(texts().history.only_a_save_can_be_named)
    clean_label = validate_version_label(label, repository.history_graph().all_labels())
    return _name_save(repository, save, clean_label, note)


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
    known = {
        file.relative_path: cache.lookup(file.relative_path, file.status) for file in scanned_files
    }
    to_copy = [
        file
        for file in scanned_files
        if (entry := known[file.relative_path]) is None or not blobs.has_blob(entry.blob_hash)
    ]
    # At most this much: a file whose content is stored already (a copy, a file put back) adds
    # nothing, but that is only known once it is read.
    check_room(repository.store.root, sum(file.status.size_bytes for file in to_copy))
    entries = {}
    pending = {}
    for file in scanned_files:
        entry = known[file.relative_path]
        if entry is None or not blobs.has_blob(entry.blob_hash):
            try:
                entry = blobs.store_file(file.absolute_path)
            except FileInUseError:
                pending[file.relative_path] = file.status.size_bytes
                continue
            except FileNotFoundError:
                if is_gone(file.absolute_path):
                    continue  # deleted since the scan (a DAW's temporary file): not kept
                raise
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


def _suggest_label_after(graph: HistoryGraph, snapshot_id: str | None) -> str:
    version = graph.nearest_version(snapshot_id)
    after = version.label if version and version.kind is not SnapshotKind.STARTING_POINT else None
    return suggest_next_version_label(after, graph.all_labels())


def _versions_compared_to(graph: HistoryGraph, version_id: str) -> list[Snapshot]:
    """The versions saved after it (across saves) that describe their changes against it."""
    reached = {version_id}
    found: list[Snapshot] = []
    for snapshot in reversed(graph.snapshots_newest_first):  # oldest first
        if snapshot.parent_id not in reached:
            continue
        reached.add(snapshot.snapshot_id)
        base = graph.compared_to(snapshot.kind, snapshot.parent_id)
        if not snapshot.is_save and base is not None and base.snapshot_id == version_id:
            found.append(snapshot)
    return found


def _is_unchanged_tip(repository: ProjectRepository, head: Snapshot) -> bool:
    """Nothing was saved from it, and the project folder still holds exactly its files."""
    if repository.history_graph().children_of(head.snapshot_id):
        return False
    return repository.working_manifest().compare_to(repository.tracked(head.manifest)).is_empty


def _name_save(
    repository: ProjectRepository, save: Snapshot, label: str, note: str
) -> SnapshotCreation:
    """The save becomes a version: it gets the name and note, and now describes everything that
    changed since the version before it. Versions after it described their changes since that
    older version too; now they describe them since this one."""
    base = repository.history_graph().compared_to(SnapshotKind.VERSION, save.parent_id)
    named = dataclasses.replace(
        save,
        label=label,
        note=note.strip(),
        kind=SnapshotKind.VERSION,
        change_summary=describe_snapshot_changes(repository, base, save),
    )
    repository.update_snapshot_metadata(named)
    for later in _versions_compared_to(repository.history_graph(), named.snapshot_id):
        repository.update_snapshot_metadata(
            dataclasses.replace(
                later, change_summary=describe_snapshot_changes(repository, named, later)
            )
        )
    return SnapshotCreation(
        named, find_external_samples(repository.project_folder, named.project_summary)
    )
