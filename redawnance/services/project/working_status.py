"""Is the working project different from the snapshot it was last saved as / restored from?"""

from dataclasses import dataclass

from redawnance.core.change_summarizer import is_only_saved_again
from redawnance.core.models.file_manifest import FileChanges
from redawnance.services.project.external_samples import find_external_samples
from redawnance.services.project.pending_files import fill_in_pending_files
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_project import WorkingProject


@dataclass(frozen=True, slots=True)
class WorkingStatus:
    head_snapshot_id: str | None
    file_changes: FileChanges
    # False when the only difference is the set saved again with nothing the app tracks changed
    # (DAWs like Live rewrite the file on every save). Meaningless when nothing is modified.
    has_tracked_changes: bool = True
    # Samples the set on disk uses from outside the project folder: snapshots cannot store them.
    external_sample_count: int = 0
    # Files another program holds open right now (Live does that after recording): a snapshot
    # records them as pending and stores them once they can be read.
    files_in_use: tuple[str, ...] = ()
    # Ids of versions whose pending files were all stored during this check.
    completed_versions: tuple[str, ...] = ()

    @property
    def is_modified(self) -> bool:
        return not self.file_changes.is_empty


def get_working_status(repository: ProjectRepository) -> WorkingStatus:
    """Runs every few seconds: the folder is read once and the set only when its content changed.

    It is also when files versions are waiting for get stored, as soon as they can be read.
    """
    completed_versions = fill_in_pending_files(repository)
    working = WorkingProject.read(repository)
    external_sample_count = len(find_external_samples(working.folder, working.set_summary))
    files_in_use = tuple(sorted(working.manifest.pending))
    head = repository.head_snapshot()
    if head is None:
        added = FileChanges(added=tuple(sorted(working.manifest)))
        return WorkingStatus(
            None,
            added,
            external_sample_count=external_sample_count,
            files_in_use=files_in_use,
            completed_versions=completed_versions,
        )
    file_changes = working.manifest.compare_to(repository.tracked(head.manifest))
    only_saved_again = is_only_saved_again(
        head.project_summary, working.set_summary, file_changes, working.main_set_path
    )
    return WorkingStatus(
        head.snapshot_id,
        file_changes,
        has_tracked_changes=not only_saved_again,
        external_sample_count=external_sample_count,
        files_in_use=files_in_use,
        completed_versions=completed_versions,
    )
