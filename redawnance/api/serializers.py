"""Convert core models and service results into the frontend payloads."""

from pathlib import Path, PurePath

from redawnance.api.payloads import (
    ChangeGroupPayload,
    CleanupPlanPayload,
    CleanupResultPayload,
    CopiedPayload,
    DeletedPayload,
    DeletionPlanPayload,
    ExternalSamplePayload,
    HistoryRemovalPlanPayload,
    MovedAudioPayload,
    ProjectPayload,
    ProjectSearchPayload,
    RecentProjectPayload,
    RestoredPayload,
    SelectionDeletionPlanPayload,
    SnapshotCreatedPayload,
    SnapshotNamePayload,
    SnapshotPayload,
    ThinningPlanPayload,
    UnsavedChangesPayload,
    UnusedAudioPayload,
    WorkingStatusPayload,
)
from redawnance.api.ports import PreviewServer
from redawnance.core.export_folder_rules import is_inside_project
from redawnance.core.folder_names import display_name
from redawnance.core.history_graph import HistoryGraph
from redawnance.core.history_record_rules import is_in_a_history_folder
from redawnance.core.models.change_summary import ChangeSummary
from redawnance.core.models.graph_node import GraphNode
from redawnance.core.models.project_search_progress import ProjectSearchProgress
from redawnance.core.models.snapshot import Snapshot
from redawnance.services.history.cleanup import CleanupPlan, CleanupResult
from redawnance.services.history.delete import (
    DeletionPlan,
    DeletionResult,
    SelectionDeletionPlan,
)
from redawnance.services.history.history_removal import HistoryRemovalPlan
from redawnance.services.history.restore import RestoreResult
from redawnance.services.history.save_thinning import ThinningPlan
from redawnance.services.history.snapshots import SnapshotCreation
from redawnance.services.history.unsaved_changes import UnsavedChanges
from redawnance.services.project.app_session import RecentProject
from redawnance.services.project.external_samples import ExternalSample, find_external_samples
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.unused_audio import MovedAudio, UnusedAudio
from redawnance.services.project.working_status import WorkingStatus


def serialize_project(
    repository: ProjectRepository, status: WorkingStatus, previews: PreviewServer
) -> ProjectPayload:
    graph = repository.history_graph()
    nodes = graph.layout()
    lane_by_branch_id = {node.branch_id: node.lane for node in nodes}
    return {
        "name": display_name(repository.project_folder),
        "folder": str(repository.project_folder),
        "daw": {"name": repository.daw.name, "shortName": repository.daw.short_name},
        "laneCount": max((node.lane for node in nodes), default=-1) + 1,
        "unreadableSnapshotRecords": list(repository.unreadable_snapshot_records),
        "snapshots": [
            _serialize_snapshot(graph, node, repository.project_folder, previews) for node in nodes
        ],
        "branches": [
            {
                "id": branch.branch_id,
                "name": branch.name,
                "lane": lane_by_branch_id[branch.branch_id],
                "tipId": branch.tip_id,
                "forkedFromId": branch.forked_from_id,
            }
            for branch in graph.branches
        ],
        "status": serialize_working_status(status),
    }


def serialize_working_status(status: WorkingStatus) -> WorkingStatusPayload:
    return {
        "headSnapshotId": status.head_snapshot_id,
        "isModified": status.is_modified,
        "changedFileCount": status.file_changes.total_count,
        "hasTrackedChanges": status.is_modified and status.has_tracked_changes,
        "externalSampleCount": status.external_sample_count,
        "filesInUse": list(status.files_in_use),
        "completedVersions": list(status.completed_versions),
    }


def serialize_change_summary(summary: ChangeSummary) -> list[ChangeGroupPayload]:
    return [
        {"kind": group.kind, "title": group.title, "lines": list(group.lines)}
        for group in summary.groups
    ]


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
        "safetySnapshot": _serialize_name(safety_snapshot) if safety_snapshot else None,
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


def serialize_recent_projects(projects: list[RecentProject]) -> list[RecentProjectPayload]:
    return [
        {
            "name": display_name(project.folder),
            "folder": str(project.folder),
            "isOpen": project.is_open,
            "isAvailable": project.is_available,
        }
        for project in projects
    ]


def serialize_project_search(progress: ProjectSearchProgress) -> ProjectSearchPayload:
    return {
        "folder": str(progress.folder) if progress.folder is not None else None,
        "isRunning": progress.is_running,
        "foldersLookedAt": progress.folders_looked_at,
        "currentFolder": (
            str(progress.current_folder) if progress.current_folder is not None else None
        ),
        "found": [
            {
                "folder": str(found.folder),
                "name": display_name(found.folder),
                "hasHistory": found.has_history,
            }
            for found in progress.found
        ],
        "wasCancelled": progress.was_cancelled,
    }


def serialize_deletion_plan(plan: DeletionPlan) -> DeletionPlanPayload:
    return {
        "label": plan.label,
        "kind": plan.kind,
        "later": [_serialize_name(snapshot) for snapshot in plan.later],
        "parent": _serialize_name(plan.parent) if plan.parent else None,
        "freedBytes": plan.freed_bytes,
        "isCurrent": plan.is_current,
        "allLater": [_serialize_name(snapshot) for snapshot in plan.all_later],
        "freedBytesWithLater": plan.freed_bytes_with_later,
        "laterIncludeCurrent": plan.later_include_current,
    }


def serialize_selection_deletion_plan(
    plan: SelectionDeletionPlan,
) -> SelectionDeletionPlanPayload:
    return {"freedBytes": plan.freed_bytes, "includesCurrent": plan.includes_current}


def serialize_thinning_plan(plan: ThinningPlan) -> ThinningPlanPayload:
    return {
        "saveIds": [save.snapshot_id for save in plan.to_delete],
        "saveCount": plan.save_count,
        "freedBytes": plan.freed_bytes,
    }


def serialize_deletion(result: DeletionResult, project: ProjectPayload) -> DeletedPayload:
    return {
        "label": result.label,
        "deletedCount": result.deleted_count,
        "freedBytes": result.freed_bytes,
        "project": project,
    }


def serialize_cleanup_plan(plan: CleanupPlan) -> CleanupPlanPayload:
    return {
        "storedBytes": plan.stored_bytes,
        "unusedFileCount": len(plan.unused_files),
        "unusedBytes": plan.unused_bytes,
        "unreadableVersionCount": plan.unreadable_version_count,
    }


def serialize_history_removal_plan(plan: HistoryRemovalPlan) -> HistoryRemovalPlanPayload:
    return {
        "projectName": plan.project_name,
        "versionCount": plan.version_count,
        "storedBytes": plan.stored_bytes,
    }


def serialize_unused_audio(unused: UnusedAudio) -> UnusedAudioPayload:
    return {
        "files": [{"path": file.path, "sizeBytes": file.size_bytes} for file in unused.files],
        "totalBytes": unused.total_bytes,
        "blockedReason": unused.blocked_reason,
    }


def serialize_moved_audio(moved: MovedAudio, project: ProjectPayload) -> MovedAudioPayload:
    return {
        "movedCount": len(moved.moved),
        "movedBytes": moved.moved_bytes,
        "failedFiles": list(moved.failed),
        "project": project,
    }


def serialize_cleanup_result(result: CleanupResult) -> CleanupResultPayload:
    return {"removedFileCount": result.removed_file_count, "freedBytes": result.freed_bytes}


def serialize_external_samples(samples: list[ExternalSample]) -> list[ExternalSamplePayload]:
    return [{"path": sample.path, "isMissing": sample.is_missing} for sample in samples]


def _serialize_name(snapshot: Snapshot) -> SnapshotNamePayload:
    return {"label": snapshot.label, "kind": snapshot.kind}


def _serialize_snapshot(
    graph: HistoryGraph, node: GraphNode, project_folder: Path, previews: PreviewServer
) -> SnapshotPayload:
    snapshot = graph.get_snapshot(node.snapshot_id)
    summary = snapshot.project_summary
    return {
        "id": snapshot.snapshot_id,
        "label": snapshot.label,
        "note": snapshot.note,
        "createdAt": snapshot.created_at.isoformat(),
        "parentId": snapshot.parent_id,
        "branchId": node.branch_id,
        "row": node.row,
        "lane": node.lane,
        "kind": snapshot.kind,
        "isTip": graph.is_tip(snapshot.snapshot_id),
        "pendingFileCount": len(_own_pending_files(snapshot)),
        "missingFileCount": sum(
            1 for path in _own_pending_files(snapshot) if not (project_folder / path).is_file()
        ),
        "updatedAt": snapshot.updated_at.isoformat() if snapshot.updated_at else None,
        "canUndoUpdate": (
            snapshot.previous_content is not None and not graph.children_of(snapshot.snapshot_id)
        ),
        "changeSummary": serialize_change_summary(snapshot.change_summary),
        "mainSetPath": snapshot.main_set_path,
        "savedWith": summary.saved_with if summary else None,
        "tempoBpm": summary.tempo_bpm if summary else None,
        "trackCount": summary.track_count if summary else None,
        "fileCount": len(snapshot.manifest),
        "externalSampleCount": len(find_external_samples(project_folder, summary)),
        "previewFileName": snapshot.preview.file_name if snapshot.preview else None,
        "previewUrl": (
            # The content hash as version: a newly attached preview never plays a cached old one.
            previews.url_for(snapshot.snapshot_id, snapshot.preview.blob_hash[:12])
            if snapshot.preview
            else None
        ),
        "totalSizeBytes": snapshot.manifest.total_size_bytes,
        "importedFrom": snapshot.imported_from,
    }


def shown_export_folder(kept: str) -> str:
    r"""An export folder as the window shows it: "Exports", "Mixes\Final" (this system's
    separators) or a full path outside the project."""
    return str(PurePath(kept)) if is_inside_project(kept) else kept


def _own_pending_files(snapshot: Snapshot) -> list[str]:
    """Not one in the history of a project inside this one (core/history_record_rules.py)."""
    return [path for path in snapshot.manifest.pending if not is_in_a_history_folder(path)]
