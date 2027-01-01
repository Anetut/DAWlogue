"""What changed in the project folder that is not in a snapshot yet, shown before saving."""

from dataclasses import dataclass

from redawnance.core.models.change_summary import ChangeSummary
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.core.models.version_match import VersionMatch
from redawnance.core.version_matcher import find_matching_version
from redawnance.services.history.change_description import describe_changes_since_head
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_project import WorkingProject


@dataclass(frozen=True, slots=True)
class UnsavedChanges:
    is_modified: bool  # False when the project folder still matches the current snapshot
    change_summary: ChangeSummary
    # An earlier version the project is back at, e.g. after undoing in the DAW (a hint only).
    matching_version: VersionMatch | None = None


def describe_unsaved_changes(
    repository: ProjectRepository, kind: SnapshotKind = SnapshotKind.VERSION
) -> UnsavedChanges:
    """What a snapshot of `kind` saved now would record as changed, without storing anything: as
    a version (the "Save snapshot" dialog), or as a save, which is what changed since the snapshot
    the project is on ("View changes").

    On a save that still matches the folder, nothing is unsaved, but saving a version names that
    save: what changed is then everything since the version before it.
    """
    working = WorkingProject.read(repository)
    head = repository.head_snapshot()
    is_unchanged = (
        head is not None and working.manifest.compare_to(repository.tracked(head.manifest)).is_empty
    )
    names_the_save = head is not None and head.is_save and kind is not SnapshotKind.SAVE
    if head is not None and is_unchanged and not names_the_save:
        return UnsavedChanges(is_modified=False, change_summary=ChangeSummary(groups=()))
    earlier_versions = [
        repository.tracked_view(snapshot)  # as the folder is compared with it
        for snapshot in repository.history_graph().snapshots_newest_first
        if snapshot is not head and not snapshot.is_save
    ]
    return UnsavedChanges(
        is_modified=not is_unchanged,
        change_summary=describe_changes_since_head(repository, working, kind),
        matching_version=None
        if is_unchanged
        else find_matching_version(earlier_versions, working.manifest, working.set_summary),
    )
