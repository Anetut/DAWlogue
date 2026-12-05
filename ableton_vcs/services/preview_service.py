"""Audio previews: attach a chosen audio file to a snapshot, play it, save a copy, remove it."""

import dataclasses
import shutil
from pathlib import Path

from ableton_vcs.constants import PREVIEW_AUDIO_SUFFIXES
from ableton_vcs.core.models.snapshot import PreviewAttachment, Snapshot
from ableton_vcs.errors import PreviewError
from ableton_vcs.services.project.project_repository import ProjectRepository


def attach_preview(repository: ProjectRepository, snapshot_id: str, audio_file: Path) -> Snapshot:
    """Store a copy of the audio file and link it to the snapshot (replacing any previous one)."""
    snapshot = repository.get_snapshot(snapshot_id)
    if audio_file.suffix.lower() not in PREVIEW_AUDIO_SUFFIXES:
        raise PreviewError(f"'{audio_file.name}' is not an audio file the app can play.")
    if not audio_file.is_file():
        raise PreviewError(f"The audio file '{audio_file.name}' no longer exists.")
    entry = repository.store.blobs.store_file(audio_file)
    updated = dataclasses.replace(
        snapshot, preview=PreviewAttachment(blob_hash=entry.blob_hash, file_name=audio_file.name)
    )
    repository.update_snapshot_metadata(updated)
    return updated


def remove_preview(repository: ProjectRepository, snapshot_id: str) -> Snapshot:
    """Unlink the preview from the snapshot. The version's files are not touched."""
    snapshot = repository.get_snapshot(snapshot_id)
    if snapshot.preview is None:
        raise PreviewError("This snapshot has no audio preview.")
    updated = dataclasses.replace(snapshot, preview=None)
    repository.update_snapshot_metadata(updated)
    return updated


def get_preview_file(repository: ProjectRepository, snapshot_id: str) -> tuple[Path, str]:
    """Where the preview's bytes are stored, plus its original file name (for the audio type)."""
    preview = repository.get_snapshot(snapshot_id).preview
    if preview is None:
        raise PreviewError("This snapshot has no audio preview.")
    return repository.store.blobs.blob_path(preview.blob_hash), preview.file_name


def save_preview_copy(repository: ProjectRepository, snapshot_id: str, target: Path) -> None:
    """Write the stored preview to `target`, e.g. to send the mix to someone."""
    stored_path, _file_name = get_preview_file(repository, snapshot_id)
    try:
        shutil.copyfile(stored_path, target)
    except OSError as error:
        raise PreviewError(
            f"Could not save the audio file to '{target}': {error.strerror}"
        ) from error
