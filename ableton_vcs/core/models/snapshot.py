"""A saved version of the project."""

from dataclasses import dataclass
from datetime import datetime

from ableton_vcs.core.models.change_summary import ChangeSummary
from ableton_vcs.core.models.file_manifest import FileManifest
from ableton_vcs.core.models.project_summary import ProjectSummary


@dataclass(frozen=True, slots=True)
class PreviewAttachment:
    """An exported audio file attached to a snapshot so the version can be listened to."""

    blob_hash: str
    file_name: str


@dataclass(frozen=True, slots=True)
class Snapshot:
    """Immutable project content (manifest) plus descriptive metadata.

    `change_summary` is relative to the parent snapshot and computed once at creation.
    `main_set_path` is the .als that was saved most recently when the snapshot was taken.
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
