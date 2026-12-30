"""A saved version of the project."""

from dataclasses import dataclass
from datetime import datetime

from redawnance.core.models.change_summary import ChangeSummary
from redawnance.core.models.file_manifest import FileManifest
from redawnance.core.models.project_summary import ProjectSummary
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.texts import texts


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

    Its `kind` says what it is (SnapshotKind). A save is kept by itself each time the set is
    saved in the DAW; it has no label until it is named as a version. A save's `change_summary`
    is relative to its parent; any other kind's to the version before it, skipping the saves in
    between (HistoryGraph.compared_to).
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
    kind: SnapshotKind = SnapshotKind.VERSION
    updated_at: datetime | None = None  # when "Update this version" last replaced the content
    previous_content: SnapshotContent | None = None
    # A save made from an older copy the DAW kept by itself (Live's Backup folder), on the first
    # open: the copy's file name. Only its set comes from then; the other files are as they were
    # when it was imported.
    imported_from: str | None = None

    @property
    def is_save(self) -> bool:
        """Saves are looked past when naming and comparing versions: the most common question."""
        return self.kind is SnapshotKind.SAVE

    @property
    def name_in_text(self) -> str:
        """How messages refer to it: its label, or for a save or the starting point, which have
        none, their name in the app's texts ("the save")."""
        history = texts().history
        if self.kind is SnapshotKind.SAVE:
            return history.save_in_text
        if self.kind is SnapshotKind.STARTING_POINT:
            return history.starting_point_in_text
        return self.label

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
