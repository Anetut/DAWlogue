"""Describe how the working project differs from the version it is on, in words."""

from dawlogue.core.change_summarizer import describe_initial_snapshot, summarize_changes
from dawlogue.core.models.change_summary import ChangeSummary
from dawlogue.core.models.snapshot import Snapshot
from dawlogue.services.external_samples import find_collected_samples
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.project.working_project import WorkingProject


def describe_changes_since_head(
    repository: ProjectRepository, working: WorkingProject
) -> ChangeSummary:
    """What a snapshot of `working` records as changed: against the head, or the whole project."""
    return describe_changes_since(repository.head_snapshot(), working)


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
