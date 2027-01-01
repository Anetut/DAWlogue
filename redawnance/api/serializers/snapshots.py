"""A snapshot in the tree, its change summary, and its name in messages."""

from pathlib import Path

from redawnance.api.payloads.snapshots import (
    ChangeGroupPayload,
    SnapshotNamePayload,
    SnapshotPayload,
)
from redawnance.api.ports import PreviewServer
from redawnance.core.history_graph import HistoryGraph
from redawnance.core.history_record_rules import is_in_a_history_folder
from redawnance.core.models.change_summary import ChangeSummary
from redawnance.core.models.graph_node import GraphNode
from redawnance.core.models.snapshot import Snapshot
from redawnance.services.project.external_samples import find_external_samples


def serialize_snapshot(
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


def serialize_change_summary(summary: ChangeSummary) -> list[ChangeGroupPayload]:
    return [
        {"kind": group.kind, "title": group.title, "lines": list(group.lines)}
        for group in summary.groups
    ]


def serialize_name(snapshot: Snapshot) -> SnapshotNamePayload:
    return {"label": snapshot.label, "kind": snapshot.kind}


def _own_pending_files(snapshot: Snapshot) -> list[str]:
    """Not one in the history of a project inside this one (core/history_record_rules.py)."""
    return [path for path in snapshot.manifest.pending if not is_in_a_history_folder(path)]
