"""Describe in words how the project differs from an earlier snapshot.

A save is compared with the snapshot it follows; a version with the version before it, skipping
the saves in between (HistoryGraph.compared_to), so a version says everything that changed in it.
"""

from redawnance.core.change_summarizer import (
    describe_initial_snapshot,
    summarize_changes,
)
from redawnance.core.models.change_summary import ChangeSummary
from redawnance.core.models.snapshot import Snapshot
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.services.project.external_samples import find_collected_samples
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_project import WorkingProject


def describe_changes_since_head(
    repository: ProjectRepository,
    working: WorkingProject,
    kind: SnapshotKind = SnapshotKind.VERSION,
) -> ChangeSummary:
    """What a snapshot of `working` on top of the head records as changed: against the
    snapshot it is compared with, or the whole project."""
    base = repository.history_graph().compared_to(kind, repository.state.head_snapshot_id)
    return describe_changes_since(repository.tracked_view(base), working)


def describe_changes_since(base: Snapshot | None, working: WorkingProject) -> ChangeSummary:
    """What changed from `base` to `working`; without a base, the whole project."""
    summary = working.set_summary
    if base is None:
        return describe_initial_snapshot(summary, file_count=len(working.manifest))
    return summarize_changes(
        base.project_summary,
        summary,
        working.manifest.compare_to(base.manifest),
        working.main_set_path,
        find_collected_samples(working.folder, base.project_summary, summary, working.manifest),
    )


def describe_snapshot_changes(
    repository: ProjectRepository, base: Snapshot | None, snapshot: Snapshot
) -> ChangeSummary:
    """What changed from `base` to a stored snapshot, as if it had been saved right after it;
    both as the folder is compared with them (ProjectRepository.tracked)."""
    base = repository.tracked_view(base)
    snapshot = repository.tracked_view(snapshot)
    if base is None:
        return describe_initial_snapshot(
            snapshot.project_summary, file_count=len(snapshot.manifest)
        )
    return summarize_changes(
        base.project_summary,
        snapshot.project_summary,
        snapshot.manifest.compare_to(base.manifest),
        snapshot.main_set_path,
        find_collected_samples(
            repository.project_folder,
            base.project_summary,
            snapshot.project_summary,
            snapshot.manifest,
        ),
    )
