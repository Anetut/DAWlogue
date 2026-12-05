"""Describe how the working project differs from the version it is on, in words."""

from ableton_vcs.core.change_summarizer import describe_initial_snapshot, summarize_changes
from ableton_vcs.core.models.change_summary import ChangeSummary
from ableton_vcs.services.external_samples import find_collected_samples
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.project.working_project import WorkingProject


def describe_changes_since_head(
    repository: ProjectRepository, working: WorkingProject
) -> ChangeSummary:
    """What a snapshot of `working` records as changed: against the head, or the whole project."""
    head = repository.head_snapshot()
    summary = working.set_summary
    if head is None:
        return describe_initial_snapshot(summary, file_count=len(working.manifest))
    return summarize_changes(
        head.project_summary,
        summary,
        working.manifest.compare_to(head.manifest),
        working.main_set_path,
        find_collected_samples(working.folder, head.project_summary, summary, working.manifest),
    )
