"""A saved version of the project."""

from dataclasses import dataclass
from datetime import datetime

from dawlogue.core.models.change_summary import ChangeSummary
from dawlogue.core.models.file_manifest import FileManifest
from dawlogue.core.models.project_summary import ProjectSummary


@dataclass(frozen=True, slots=True)
class PreviewAttachment:
    """An exported audio file attached to a snapshot so the version can be listened to."""

    blob_hash: str
    file_name: str


@dataclass(frozen=True, slots=True)
class SnapshotContent:
    """What a version held before "Update this version" replaced it, kept so that can be undone."""

    manifest: FileManifest
    main_set_path: str | None
    project_summary: ProjectSummary | None
    change_summary: ChangeSummary


@dataclass(frozen=True, slots=True)
class Snapshot:
    """Project content (manifest) plus descriptive metadata.

    `change_summary` is relative to the parent snapshot.
    `main_set_path` is the set file saved most recently when the snapshot was taken.
    The content only changes through "Update this version", on a version nothing was saved from;
    `previous_content` then keeps what it held before, one step back.
    """

    snapshot_id: str
    label: str
    note: str
    created_at: datetime
    parent_id: str | None
    manifest: FileManifest
    main_set_path: str | None
    project_summary: ProjectSummary | None
    change_summary: ChangeSummary
    preview: PreviewAttachment | None = None
    is_automatic: bool = False
    updated_at: datetime | None = None  # when "Update this version" last replaced the content
    previous_content: SnapshotContent | None = None

    @property
    def stored_blob_hashes(self) -> set[str]:
        """Every stored file this version needs: its files, its previous files, its preview."""
        hashes = {entry.blob_hash for entry in self.manifest.entries.values()}
        if self.previous_content is not None:
            hashes.update(
                entry.blob_hash for entry in self.previous_content.manifest.entries.values()
            )
        if self.preview is not None:
            hashes.add(self.preview.blob_hash)
        return hashes
