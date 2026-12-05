"""Convert core models and service results into the frontend payloads."""

from pathlib import Path

from ableton_vcs.api.payloads import (
    ProjectPayload,
    SnapshotPayload,
    WorkingStatusPayload,
)
from ableton_vcs.core.history_graph import HistoryGraph
from ableton_vcs.core.models.graph_node import GraphNode
from ableton_vcs.services.external_samples import find_external_samples
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.working_status import WorkingStatus


def serialize_project(repository: ProjectRepository, status: WorkingStatus) -> ProjectPayload:
    graph = repository.history_graph()
    nodes = graph.layout()
    lane_by_branch_id = {node.branch_id: node.lane for node in nodes}
    return {
        "name": repository.project_folder.name,
        "folder": str(repository.project_folder),
        "laneCount": max((node.lane for node in nodes), default=-1) + 1,
        "snapshots": [
            _serialize_snapshot(graph, node, repository.project_folder) for node in nodes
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
    }


def _serialize_snapshot(
    graph: HistoryGraph, node: GraphNode, project_folder: Path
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
        "isAutomatic": snapshot.is_automatic,
        "isTip": graph.is_tip(snapshot.snapshot_id),
        "changeSummary": list(snapshot.change_summary.lines),
        "mainSetPath": snapshot.main_set_path,
        "liveVersion": summary.live_version if summary else None,
        "tempoBpm": summary.tempo_bpm if summary else None,
        "trackCount": summary.track_count if summary else None,
        "fileCount": len(snapshot.manifest),
        "externalSampleCount": len(find_external_samples(project_folder, summary)),
        "totalSizeBytes": snapshot.manifest.total_size_bytes,
    }
