"""What changed in the project folder that is not in a snapshot yet, shown before saving."""

from dataclasses import dataclass

from dawlogue.core.models.change_summary import ChangeSummary
from dawlogue.core.models.version_match import VersionMatch
from dawlogue.core.version_matcher import find_matching_version
from dawlogue.services.change_description import describe_changes_since_head
from dawlogue.services.project.project_repository import ProjectRepository
from dawlogue.services.project.working_project import WorkingProject


@dataclass(frozen=True, slots=True)
class UnsavedChanges:
    is_modified: bool  # False when the project folder still matches the current snapshot
    change_summary: ChangeSummary
    # An earlier version the project is back at, e.g. after undoing in the DAW (a hint only).
    matching_version: VersionMatch | None = None


def describe_unsaved_changes(repository: ProjectRepository) -> UnsavedChanges:
    """What a snapshot taken now would record as changed, without storing anything."""
    working = WorkingProject.read(repository)
    head = repository.head_snapshot()
    if head is not None and working.manifest.compare_to(head.manifest).is_empty:
        return UnsavedChanges(is_modified=False, change_summary=ChangeSummary(groups=()))
    earlier_versions = [
        snapshot
        for snapshot in repository.history_graph().snapshots_newest_first
        if snapshot is not head
    ]
    return UnsavedChanges(
        is_modified=True,
        change_summary=describe_changes_since_head(repository, working),
        matching_version=find_matching_version(
            earlier_versions, working.manifest, working.set_summary
        ),
    )
