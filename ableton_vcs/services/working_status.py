"""Is the working project different from the snapshot it was last saved as / restored from?"""

from dataclasses import dataclass

from ableton_vcs.core.models.file_manifest import FileChanges
from ableton_vcs.services.project.project_repository import ProjectRepository


@dataclass(frozen=True, slots=True)
class WorkingStatus:
    head_snapshot_id: str | None
    file_changes: FileChanges

    @property
    def is_modified(self) -> bool:
        return not self.file_changes.is_empty


def get_working_status(repository: ProjectRepository) -> WorkingStatus:
    head = repository.head_snapshot()
    working_manifest = repository.working_manifest()
    if head is None:
        return WorkingStatus(None, FileChanges(added=tuple(sorted(working_manifest))))
    return WorkingStatus(head.snapshot_id, working_manifest.compare_to(head.manifest))
