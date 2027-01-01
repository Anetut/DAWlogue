from pathlib import Path

from redawnance.services.history.change_description import describe_snapshot_changes
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.files import write_file
from tests.builders.old_versions import INNER_HISTORY_FILE, add_version_with_inner_history


def test_a_summary_worked_out_again_leaves_an_inner_projects_history_out(
    repository: ProjectRepository, tmp_path: Path
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    inner = repository.store.blobs.store_file(write_file(tmp_path / "state.json", "inner"))
    with_inner = add_version_with_inner_history(
        repository, first, "v1.1", {INNER_HISTORY_FILE: inner}
    )

    summary = describe_snapshot_changes(repository, with_inner, first)

    assert not any("Files" in line for group in summary.groups for line in group.lines)
