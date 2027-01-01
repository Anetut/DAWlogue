"""Deleting and cleaning up."""

from redawnance.api.payloads.cleanup import (
    CleanupPlanPayload,
    CleanupResultPayload,
    DeletedPayload,
    DeletionPlanPayload,
    HistoriesDeletedPayload,
    HistoryRemovalPlanPayload,
    HistoryToRemovePayload,
    MovedAudioPayload,
    SelectionDeletionPlanPayload,
    ThinningPlanPayload,
    UnusedAudioPayload,
)
from redawnance.api.payloads.project import ProjectPayload, RecentProjectPayload
from redawnance.api.serializers.snapshots import serialize_name
from redawnance.services.history.cleanup import CleanupPlan, CleanupResult
from redawnance.services.history.delete import (
    DeletionPlan,
    DeletionResult,
    SelectionDeletionPlan,
)
from redawnance.services.history.history_removal import (
    HistoriesRemoval,
    HistoryRemovalPlan,
    HistoryToRemove,
)
from redawnance.services.history.save_thinning import ThinningPlan
from redawnance.services.project.unused_audio import MovedAudio, UnusedAudio


def serialize_deletion_plan(plan: DeletionPlan) -> DeletionPlanPayload:
    return {
        "label": plan.label,
        "kind": plan.kind,
        "later": [serialize_name(snapshot) for snapshot in plan.later],
        "parent": serialize_name(plan.parent) if plan.parent else None,
        "freedBytes": plan.freed_bytes,
        "isCurrent": plan.is_current,
        "allLater": [serialize_name(snapshot) for snapshot in plan.all_later],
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


def serialize_histories_removal_plan(plans: list[HistoryToRemove]) -> list[HistoryToRemovePayload]:
    return [
        {
            "folder": str(plan.project_folder),
            "name": plan.project_name,
            "versionCount": plan.version_count,
            "storedBytes": plan.stored_bytes,
            "whyKept": plan.why_kept,
            "isOpenHere": plan.is_open_here,
        }
        for plan in plans
    ]


def serialize_histories_removal(
    removal: HistoriesRemoval,
    known: list[RecentProjectPayload],
    recent: list[RecentProjectPayload],
) -> HistoriesDeletedPayload:
    return {
        "deletedFolders": [str(folder) for folder in removal.deleted_folders],
        "kept": [{"name": kept.project_name, "reason": kept.reason} for kept in removal.kept],
        "closedOpenProject": removal.closed_open_project,
        "known": known,
        "recent": recent,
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
