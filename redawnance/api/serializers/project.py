"""The open project, its working status, the recent projects, outside samples."""

from redawnance.api.payloads.project import (
    ExternalSamplePayload,
    ProjectPayload,
    RecentProjectPayload,
    WorkingStatusPayload,
)
from redawnance.api.ports import PreviewServer
from redawnance.api.serializers.snapshots import (
    serialize_snapshot,
)
from redawnance.core.folder_names import display_name
from redawnance.services.project.app_session import RecentProject
from redawnance.services.project.external_samples import ExternalSample
from redawnance.services.project.project_repository import ProjectRepository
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
            serialize_snapshot(graph, node, repository.project_folder, previews) for node in nodes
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


def serialize_external_samples(samples: list[ExternalSample]) -> list[ExternalSamplePayload]:
    return [{"path": sample.path, "isMissing": sample.is_missing} for sample in samples]
