"""Saving, restoring and copying versions; the export folder as shown."""

from pathlib import PurePath

from redawnance.api.payloads.history import (
    CopiedPayload,
    RestoredPayload,
    SnapshotCreatedPayload,
    UnsavedChangesPayload,
)
from redawnance.api.payloads.project import ProjectPayload
from redawnance.api.serializers.snapshots import (
    serialize_change_summary,
    serialize_name,
)
from redawnance.core.export_folder_rules import is_inside_project
from redawnance.services.history.restore import RestoreResult
from redawnance.services.history.snapshots import SnapshotCreation
from redawnance.services.history.unsaved_changes import UnsavedChanges


def serialize_unsaved_changes(unsaved: UnsavedChanges) -> UnsavedChangesPayload:
    match = unsaved.matching_version
    return {
        "isModified": unsaved.is_modified,
        "changeSummary": serialize_change_summary(unsaved.change_summary),
        "matchingVersion": (
            {"label": match.snapshot.label, "kind": match.snapshot.kind, "isExact": match.is_exact}
            if match
            else None
        ),
    }


def serialize_snapshot_creation(
    creation: SnapshotCreation, project: ProjectPayload
) -> SnapshotCreatedPayload:
    return {
        "snapshotId": creation.snapshot.snapshot_id,
        "externalSamplePaths": list(creation.external_sample_paths),
        "project": project,
    }


def serialize_restore(result: RestoreResult, project: ProjectPayload) -> RestoredPayload:
    safety_snapshot = result.safety_snapshot
    return {
        "restoredLabel": result.restored_snapshot.label,
        "safetySnapshot": serialize_name(safety_snapshot) if safety_snapshot else None,
        "missingFiles": list(result.missing_files),
        "project": project,
    }


def serialize_copy(result: RestoreResult) -> CopiedPayload:
    return {
        "label": result.restored_snapshot.label,
        "folder": str(result.folder),
        "mainSetPath": str(result.main_set_path) if result.main_set_path else None,
        "missingFiles": list(result.missing_files),
    }


def shown_export_folder(kept: str) -> str:
    r"""An export folder as the window shows it: "Exports", "Mixes\Final" (this system's
    separators) or a full path outside the project."""
    return str(PurePath(kept)) if is_inside_project(kept) else kept
