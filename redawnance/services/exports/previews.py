"""Audio previews: attach a chosen audio file to a snapshot, play it, save a copy, remove it."""

import dataclasses
import shutil
from pathlib import Path

from redawnance.constants import PREVIEW_AUDIO_SUFFIXES
from redawnance.core.models.snapshot import PreviewAttachment, Snapshot
from redawnance.errors import PreviewError
from redawnance.services.project.disk_space import check_room
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.storage.files.atomic_write import create_temporary_sibling
from redawnance.storage.files.file_swap import replace_file
from redawnance.texts import texts


def attach_preview(repository: ProjectRepository, snapshot_id: str, audio_file: Path) -> Snapshot:
    """Store a copy of the audio file and link it to the snapshot (replacing any previous one)."""
    snapshot = repository.get_snapshot(snapshot_id)
    if audio_file.suffix.lower() not in PREVIEW_AUDIO_SUFFIXES:
        raise PreviewError(texts().previews.not_playable(audio_file.name))
    if not audio_file.is_file():
        raise PreviewError(texts().previews.audio_file_gone(audio_file.name))
    check_room(repository.store.root, audio_file.stat().st_size)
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
        raise PreviewError(texts().previews.no_preview)
    updated = dataclasses.replace(snapshot, preview=None)
    repository.update_snapshot_metadata(updated)
    return updated


def get_preview_file(repository: ProjectRepository, snapshot_id: str) -> tuple[Path, str]:
    """Where the preview's bytes are stored, plus its original file name (for the audio type)."""
    preview = repository.get_snapshot(snapshot_id).preview
    if preview is None:
        raise PreviewError(texts().previews.no_preview)
    return repository.store.blobs.blob_path(preview.blob_hash), preview.file_name


def save_preview_copy(repository: ProjectRepository, snapshot_id: str, target: Path) -> None:
    """Write the stored preview to `target`, e.g. to send the mix to someone. Written next to it
    first, then swapped in: a failed copy (a full drive) leaves no half file, and a file the
    user chose to replace stays as it was."""
    stored_path, _file_name = get_preview_file(repository, snapshot_id)
    try:
        temporary_path = create_temporary_sibling(target)  # fails for a folder that is gone
        try:
            shutil.copyfile(stored_path, temporary_path)
            replace_file(temporary_path, target)
        finally:
            temporary_path.unlink(missing_ok=True)
    except OSError as error:
        raise PreviewError(texts().previews.save_failed(str(target), error.strerror)) from error
