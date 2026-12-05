"""Is the working project different from the snapshot it was last saved as / restored from?"""

from dataclasses import dataclass

from ableton_vcs.core.change_summarizer import is_only_saved_again
from ableton_vcs.core.models.file_manifest import FileChanges, FileManifest
from ableton_vcs.core.models.snapshot import Snapshot
from ableton_vcs.services.external_samples import (
    find_external_samples,
    read_current_set_summary,
)
from ableton_vcs.services.project.project_repository import ProjectRepository
from ableton_vcs.services.set_summaries import read_set_summary_by_content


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
    head = repository.head_snapshot()
    working_manifest = repository.working_manifest()
    external_sample_count = len(
        find_external_samples(repository.project_folder, read_current_set_summary(repository))
    )
    if head is None:
        return WorkingStatus(
            None,
            FileChanges(added=tuple(sorted(working_manifest))),
            external_sample_count=external_sample_count,
        )
    file_changes = working_manifest.compare_to(head.manifest)
    return WorkingStatus(
        head.snapshot_id,
        file_changes,
        has_tracked_changes=not _is_only_saved_again(
            repository, head, working_manifest, file_changes
        ),
        external_sample_count=external_sample_count,
    )


def _is_only_saved_again(
    repository: ProjectRepository,
    head: Snapshot,
    working_manifest: FileManifest,
    file_changes: FileChanges,
) -> bool:
    main_set_path = head.main_set_path
    if main_set_path is None or file_changes != FileChanges(modified=(main_set_path,)):
        return False  # cheap check first: only then is the set worth reading
    current_set = read_set_summary_by_content(
        repository.project_folder / main_set_path,
        working_manifest.entries[main_set_path].blob_hash,
    )
    return is_only_saved_again(head.project_summary, current_set, file_changes, main_set_path)
