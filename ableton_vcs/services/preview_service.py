"""Audio previews: find the user's newest export and attach it to a snapshot."""

import dataclasses
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from ableton_vcs.constants import PREVIEW_AUDIO_SUFFIXES
from ableton_vcs.core.models.snapshot import PreviewAttachment, Snapshot
from ableton_vcs.errors import PreviewError
from ableton_vcs.services.project.project_repository import ProjectRepository


@dataclass(frozen=True, slots=True)
class ExportedAudio:
    path: Path
    exported_at: datetime


def find_newest_export(repository: ProjectRepository) -> ExportedAudio | None:
    """The most recently written audio file in the watched export folder (not recursive)."""
    export_folder = repository.export_folder
    if export_folder is None or not export_folder.is_dir():
        return None
    audio_files = [
        path
        for path in export_folder.iterdir()
        if path.is_file() and path.suffix.lower() in PREVIEW_AUDIO_SUFFIXES
    ]
    if not audio_files:
        return None
    newest = max(audio_files, key=lambda path: path.stat().st_mtime_ns)
    return ExportedAudio(newest, datetime.fromtimestamp(newest.stat().st_mtime, tz=UTC))


def attach_preview(repository: ProjectRepository, snapshot_id: str, audio_file: Path) -> Snapshot:
    """Store the audio file and link it to the snapshot (replacing any previous preview)."""
    if not audio_file.is_file():
        raise PreviewError(f"The exported file '{audio_file.name}' no longer exists.")
    entry = repository.store.blobs.store_file(audio_file)
    snapshot = dataclasses.replace(
        repository.get_snapshot(snapshot_id),
        preview=PreviewAttachment(blob_hash=entry.blob_hash, file_name=audio_file.name),
    )
    repository.update_snapshot_metadata(snapshot)
    return snapshot


def attach_newest_export(repository: ProjectRepository, snapshot_id: str) -> Snapshot:
    newest_export = find_newest_export(repository)
    if newest_export is None:
        raise PreviewError(
            "No exported audio found. Set the export folder and export from Ableton first."
        )
    return attach_preview(repository, snapshot_id, newest_export.path)


def get_preview_file(repository: ProjectRepository, snapshot_id: str) -> tuple[Path, str]:
    """Where the preview's bytes are stored, plus its original file name (for the audio type)."""
    preview = repository.get_snapshot(snapshot_id).preview
    if preview is None:
        raise PreviewError("This snapshot has no audio preview.")
    return repository.store.blobs.blob_path(preview.blob_hash), preview.file_name
