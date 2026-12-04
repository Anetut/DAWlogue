"""Create snapshots of the working project."""

import secrets
from dataclasses import dataclass
from pathlib import Path, PureWindowsPath

from ableton_vcs.als.als_reader import read_als_file
from ableton_vcs.als.summary_extractor import extract_project_summary
from ableton_vcs.constants import ABLETON_SET_EXTENSION
from ableton_vcs.core.change_summarizer import describe_initial_snapshot, summarize_changes
from ableton_vcs.core.models.change_summary import ChangeSummary
from ableton_vcs.core.models.file_manifest import FileManifest
from ableton_vcs.core.models.project_summary import ProjectSummary
from ableton_vcs.core.models.snapshot import Snapshot
from ableton_vcs.core.models.version_match import VersionMatch
from ableton_vcs.core.version_label import suggest_next_version_label, validate_version_label
from ableton_vcs.core.version_matcher import find_matching_version
from ableton_vcs.errors import InvalidAbletonSetError
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.project.project_scanner import ScannedFile

_SNAPSHOT_ID_RANDOM_BYTES = 3


@dataclass(frozen=True, slots=True)
class SnapshotCreation:
    snapshot: Snapshot
    # Samples the set uses that live outside the project folder, so they were not saved.
    external_sample_paths: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class UnsavedChanges:
    is_modified: bool  # False when the project folder still matches the current snapshot
    change_summary: ChangeSummary
    # An earlier version the project is back at, e.g. after undoing in Ableton (a hint only).
    matching_version: VersionMatch | None = None


def suggest_next_label(repository: ProjectRepository) -> str:
    head = repository.head_snapshot()
    return suggest_next_version_label(
        head.label if head else None, repository.history_graph().all_labels()
    )


def describe_unsaved_changes(repository: ProjectRepository) -> UnsavedChanges:
    """What a snapshot taken now would record as changed, without storing anything."""
    scanned_files = repository.scan_working_files()
    manifest = repository.working_manifest(scanned_files)
    main_set = _find_most_recently_saved_set(scanned_files)
    project_summary = _try_extract_summary(main_set.absolute_path) if main_set else None
    head = repository.head_snapshot()
    if head is not None and manifest.compare_to(head.manifest).is_empty:
        return UnsavedChanges(is_modified=False, change_summary=ChangeSummary(lines=()))
    earlier_versions = [
        snapshot
        for snapshot in repository.history_graph().snapshots_newest_first
        if snapshot is not head
    ]
    return UnsavedChanges(
        is_modified=True,
        change_summary=_summarize_against_head(repository, manifest, project_summary),
        matching_version=find_matching_version(earlier_versions, manifest, project_summary),
    )


def create_snapshot(
    repository: ProjectRepository, label: str, note: str, is_automatic: bool = False
) -> SnapshotCreation:
    """Store every project file (new content only) and record a snapshot on top of the head."""
    clean_label = validate_version_label(label, repository.history_graph().all_labels())
    scanned_files = repository.scan_working_files()
    manifest = _store_files(repository, scanned_files)
    main_set = _find_most_recently_saved_set(scanned_files)
    project_summary = _try_extract_summary(main_set.absolute_path) if main_set else None
    created_at = repository.now()
    snapshot = Snapshot(
        snapshot_id=f"{created_at:%Y%m%dT%H%M%S}-{secrets.token_hex(_SNAPSHOT_ID_RANDOM_BYTES)}",
        label=clean_label,
        note=note.strip(),
        created_at=created_at,
        parent_id=repository.state.head_snapshot_id,
        manifest=manifest,
        main_set_path=main_set.relative_path if main_set else None,
        project_summary=project_summary,
        change_summary=_summarize_against_head(repository, manifest, project_summary),
        is_automatic=is_automatic,
    )
    repository.add_snapshot(snapshot)
    return SnapshotCreation(snapshot, _find_external_samples(repository, project_summary))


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


def _find_most_recently_saved_set(scanned_files: list[ScannedFile]) -> ScannedFile | None:
    live_sets = [
        file for file in scanned_files if file.relative_path.lower().endswith(ABLETON_SET_EXTENSION)
    ]
    return max(live_sets, key=lambda file: file.status.modified_time_ns, default=None)


def _try_extract_summary(als_path: Path) -> ProjectSummary | None:
    """A set we can't parse is still snapshotted; it just gets no musical change summary."""
    try:
        return extract_project_summary(read_als_file(als_path))
    except InvalidAbletonSetError:
        return None


def _summarize_against_head(
    repository: ProjectRepository, manifest: FileManifest, summary: ProjectSummary | None
) -> ChangeSummary:
    head = repository.head_snapshot()
    if head is None:
        return describe_initial_snapshot(summary, file_count=len(manifest))
    return summarize_changes(head.project_summary, summary, manifest.compare_to(head.manifest))


def _find_external_samples(
    repository: ProjectRepository, summary: ProjectSummary | None
) -> tuple[str, ...]:
    """Samples a copy of the project would miss: outside it and not from Ableton's own library.

    The .als says how each sample is referenced; the folder check also catches a sample inside
    the project that Live happened to reference by its full path.
    """
    if summary is None:
        return ()
    project_folder = str(repository.project_folder)
    return tuple(
        path
        for path in summary.external_sample_paths
        if not _is_inside_folder(path, project_folder)
    )


def _is_inside_folder(sample_path: str, folder: str) -> bool:
    r"""Windows-style containment check (case-insensitive, / or \); relative paths are inside."""
    sample = PureWindowsPath(sample_path)
    return not sample.is_absolute() or sample.is_relative_to(PureWindowsPath(folder))
