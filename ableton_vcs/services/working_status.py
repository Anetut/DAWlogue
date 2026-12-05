"""Is the working project different from the snapshot it was last saved as / restored from?"""

from dataclasses import dataclass

from ableton_vcs.core.change_summarizer import is_only_saved_again
from ableton_vcs.core.models.file_manifest import FileChanges
from ableton_vcs.services.external_samples import find_external_samples
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.project.working_project import WorkingProject


@dataclass(frozen=True, slots=True)
class WorkingStatus:
    head_snapshot_id: str | None
    file_changes: FileChanges
    # False when the only difference is the set saved again with nothing the app tracks changed
    # (Live rewrites the file on every save). Meaningless when nothing is modified.
    has_tracked_changes: bool = True
    # Samples the set on disk uses from outside the project folder: snapshots cannot store them.
    external_sample_count: int = 0

    @property
    def is_modified(self) -> bool:
        return not self.file_changes.is_empty


def get_working_status(repository: ProjectRepository) -> WorkingStatus:
    """Runs every few seconds: the folder is read once and the set only when its content changed."""
    working = WorkingProject.read(repository)
    external_sample_count = len(find_external_samples(working.folder, working.set_summary))
    head = repository.head_snapshot()
    if head is None:
        added = FileChanges(added=tuple(sorted(working.manifest)))
        return WorkingStatus(None, added, external_sample_count=external_sample_count)
    file_changes = working.manifest.compare_to(head.manifest)
    only_saved_again = is_only_saved_again(
        head.project_summary, working.set_summary, file_changes, working.main_set_path
    )
    return WorkingStatus(
        head.snapshot_id,
        file_changes,
        has_tracked_changes=not only_saved_again,
        external_sample_count=external_sample_count,
    )
