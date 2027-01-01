import stat
from dataclasses import replace
from pathlib import Path

import pytest

from redawnance.constants import HISTORY_STORE_FOLDER_NAME, SPACE_LEFT_FREE_BYTES
from redawnance.core.models.file_manifest import FileManifest
from redawnance.core.models.snapshot_kind import SnapshotKind
from redawnance.errors import NotEnoughSpaceError, RestoreError, UnreadableFolderError
from redawnance.services.history.restore import restore_as_copy, restore_into_working_project
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_status import get_working_status
from tests.builders.failing_disk import FailingDisk, putting_back_to, swapping_in_to
from tests.builders.files import link_file_or_skip, link_folder, read_folder, write_file
from tests.builders.old_versions import INNER_HISTORY_FILE, add_version_with_inner_history
from tests.builders.projects import SongProject


def test_restores_old_file_contents_and_removes_newer_files(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    original_set = song_project.read_file("Song.als")
    song_project.save_set(tempo=140, track_names=["Drums", "Synth"])
    write_file(song_project.folder / "Samples" / "Synth" / "pad.wav", b"pad")
    create_snapshot(repository, "v1.1", "")

    result = restore_into_working_project(repository, first.snapshot_id)

    assert song_project.read_file("Song.als") == original_set
    assert not (song_project.folder / "Samples" / "Synth").exists()
    assert result.safety_snapshot is None
    assert result.main_set_path == song_project.folder / "Song.als"
    assert repository.state.head_snapshot_id == first.snapshot_id
    assert not get_working_status(repository).is_modified


def test_changes_not_in_a_snapshot_are_snapshotted_before_restoring(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=99, track_names=["Drums"])

    safety_snapshot = restore_into_working_project(repository, first.snapshot_id).safety_snapshot

    assert safety_snapshot is not None
    assert safety_snapshot.kind is SnapshotKind.AUTOMATIC
    assert safety_snapshot.label == "v1.1"
    assert safety_snapshot.project_summary is not None
    assert safety_snapshot.project_summary.tempo_bpm == 99


def test_snapshotting_after_restoring_an_old_version_creates_a_branch(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=130, track_names=["Drums"])
    create_snapshot(repository, "v1.1", "")
    restore_into_working_project(repository, first.snapshot_id)
    song_project.save_set(tempo=90, track_names=["Drums"])
    branched = create_snapshot(repository, "v1.0.1", "").snapshot

    graph = repository.history_graph()
    assert branched.parent_id == first.snapshot_id
    assert len(graph.branches) == 2
    assert graph.branch_of(branched.snapshot_id).name == "branch from v1.0"


def test_excluded_files_are_left_alone(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    restore_into_working_project(repository, first.snapshot_id)
    assert (song_project.folder / "Backup" / "Song [2026-01-01].als").exists()
    assert (song_project.folder / "Samples" / "kick.wav.asd").exists()


def test_restore_as_copy_writes_snapshot_into_new_folder(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    destination = song_project.root / "Song v1.0"
    result = restore_as_copy(repository, first.snapshot_id, destination)
    assert (destination / "Samples" / "kick.wav").read_bytes() == b"kick"
    assert result.main_set_path == destination / "Song.als"


def test_restore_as_copy_refuses_non_empty_destination(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    with pytest.raises(RestoreError):
        restore_as_copy(repository, first.snapshot_id, song_project.folder)


def test_a_file_that_cannot_be_changed_stops_the_restore_before_anything_changes(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=140, track_names=["Drums", "Synth"])
    take = song_project.folder / "Samples" / "Recorded" / "take.wav"
    write_file(take, b"take")
    second = create_snapshot(repository, "v1.1", "").snapshot
    set_before = song_project.read_file("Song.als")
    take.chmod(stat.S_IREAD)  # stands in for a recording the music program still holds open
    try:
        with pytest.raises(
            RestoreError, match=r"another program has 'Samples/Recorded/take\.wav' open"
        ):
            restore_into_working_project(repository, first.snapshot_id)
        assert song_project.read_file("Song.als") == set_before
        assert take.exists()
        assert repository.state.head_snapshot_id == second.snapshot_id
    finally:
        take.chmod(stat.S_IREAD | stat.S_IWRITE)


def test_a_linked_folder_leading_out_of_the_project_stops_the_restore_before_writing(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    elsewhere = song_project.folder.parent / "Elsewhere"
    elsewhere.mkdir()
    (song_project.folder / "Samples" / "kick.wav").unlink()
    (song_project.folder / "Samples" / "kick.wav.asd").unlink()
    (song_project.folder / "Samples").rmdir()
    link_folder(song_project.folder / "Samples", elsewhere)

    with pytest.raises(RestoreError, match="outside the project folder"):
        restore_into_working_project(repository, first.snapshot_id)

    assert list(elsewhere.iterdir()) == []


def test_a_linked_folder_and_what_it_holds_are_never_kept_and_survive_a_restore(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    library = write_file(song_project.folder.parent / "Library" / "pad.wav", b"pad").parent
    link = link_folder(song_project.folder / "Samples" / "Library", library)
    second = create_snapshot(repository, "v1.1", "").snapshot

    restore_into_working_project(repository, first.snapshot_id)

    assert not any(path.startswith("Samples/Library") for path in second.manifest)
    assert link.is_dir()
    assert (library / "pad.wav").read_bytes() == b"pad"


def test_a_linked_file_an_old_version_does_not_have_stays_after_a_restore(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    outside = write_file(song_project.folder.parent / "take.wav", b"take")
    link = link_file_or_skip(song_project.folder / "Samples" / "take.wav", outside)

    restore_into_working_project(repository, first.snapshot_id)

    assert link.is_symlink()
    assert outside.read_bytes() == b"take"


@pytest.fixture
def two_versions(song_project: SongProject, repository: ProjectRepository) -> str:
    """v1.0, then v1.1 with another set and kick; the project is on v1.1. v1.0's id."""
    first = create_snapshot(repository, "v1.0", "").snapshot
    song_project.save_set(tempo=140, track_names=["Drums", "Synth"])
    write_file(song_project.folder / "Samples" / "kick.wav", b"harder kick")
    create_snapshot(repository, "v1.1", "")
    return first.snapshot_id


def test_a_full_disk_while_copying_leaves_the_project_as_it_was(
    song_project: SongProject,
    repository: ProjectRepository,
    two_versions: str,
    failing_disk: FailingDisk,
) -> None:
    before = read_folder(song_project.folder, skip=HISTORY_STORE_FOLDER_NAME)
    head_before = repository.state.head_snapshot_id
    failing_disk.fail_copies(lambda _source, target: target.name.startswith(".Song.als."))

    with pytest.raises(RestoreError, match=r"Nothing was changed\. Close the set"):
        restore_into_working_project(repository, two_versions)

    assert read_folder(song_project.folder, skip=HISTORY_STORE_FOLDER_NAME) == before
    assert repository.state.head_snapshot_id == head_before


def test_a_rename_that_fails_halfway_puts_every_file_back(
    song_project: SongProject,
    repository: ProjectRepository,
    two_versions: str,
    failing_disk: FailingDisk,
) -> None:
    before = read_folder(song_project.folder, skip=HISTORY_STORE_FOLDER_NAME)
    failing_disk.fail_renames(swapping_in_to(song_project.folder / "Song.als"))

    with pytest.raises(RestoreError, match=r"Nothing was changed\. Close the set"):
        restore_into_working_project(repository, two_versions)

    assert read_folder(song_project.folder, skip=HISTORY_STORE_FOLDER_NAME) == before
    assert not get_working_status(repository).is_modified


def test_when_putting_back_fails_too_the_message_names_the_version_with_everything(
    song_project: SongProject,
    repository: ProjectRepository,
    two_versions: str,
    failing_disk: FailingDisk,
) -> None:
    kick = song_project.folder / "Samples" / "kick.wav"
    failing_disk.fail_renames(
        lambda source, target: (
            swapping_in_to(song_project.folder / "Song.als")(source, target)
            or putting_back_to(kick)(source, target)
        )
    )

    with pytest.raises(RestoreError, match=r"Everything from before is in v1\.1"):
        restore_into_working_project(repository, two_versions)

    assert [path.read_bytes() for path in kick.parent.glob(".kick.wav.*.replaced")] == [
        b"harder kick"
    ]


def test_a_copy_that_fails_leaves_no_folder_behind(
    song_project: SongProject,
    repository: ProjectRepository,
    two_versions: str,
    failing_disk: FailingDisk,
    tmp_path: Path,
) -> None:
    failing_disk.fail_copies(lambda _source, target: target.name.startswith(".Song.als."))
    destination = tmp_path / "Copies" / "Song v1.0"

    with pytest.raises(RestoreError, match="Nothing was left in its folder"):
        restore_as_copy(repository, two_versions, destination)

    assert not destination.exists()


def test_an_old_file_left_behind_after_restoring_still_counts_as_restored(
    song_project: SongProject,
    repository: ProjectRepository,
    two_versions: str,
    failing_disk: FailingDisk,
) -> None:
    failing_disk.fail_deletes(lambda path: path.name.endswith(".replaced"))

    restore_into_working_project(repository, two_versions)

    assert repository.state.head_snapshot_id == two_versions
    assert not get_working_status(repository).is_modified  # the leftovers are no part of it
    assert list(song_project.folder.glob(".Song.als.*.replaced"))


def test_nothing_is_restored_while_a_folder_cannot_be_read(
    song_project: SongProject,
    repository: ProjectRepository,
    two_versions: str,
    failing_disk: FailingDisk,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    write_file(song_project.folder / "Samples" / "Locked" / "take.wav", b"take")
    before = read_folder(song_project.folder, skip=HISTORY_STORE_FOLDER_NAME)
    head_before = repository.state.head_snapshot_id
    failing_disk.fail_listing(song_project.folder / "Samples" / "Locked")

    with pytest.raises(UnreadableFolderError, match="Samples/Locked"):
        restore_into_working_project(repository, two_versions)

    monkeypatch.undo()  # the folder can be read again, so the check below sees all of it
    assert read_folder(song_project.folder, skip=HISTORY_STORE_FOLDER_NAME) == before
    assert repository.state.head_snapshot_id == head_before


def test_restoring_never_touches_the_history_of_a_project_inside_this_one(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    inner = SongProject(song_project.folder / "Ideas")
    create_snapshot(inner.open_repository(), "v1.0", "an idea")
    inner_history = read_folder(inner.folder / HISTORY_STORE_FOLDER_NAME)
    second = create_snapshot(repository, "v1.1", "").snapshot

    restore_into_working_project(repository, first.snapshot_id)

    assert not any(".redawnance" in path for path in second.manifest)
    assert read_folder(inner.folder / HISTORY_STORE_FOLDER_NAME) == inner_history


def test_a_version_kept_before_with_a_nested_history_in_it_neither_restores_nor_copies_it(
    song_project: SongProject, repository: ProjectRepository, tmp_path: Path
) -> None:
    """Histories made before nested histories were left out hold their files as the song's."""
    first = create_snapshot(repository, "v1.0", "").snapshot
    nested = "Ideas/Song Project/.redawnance/state.json"
    entry = repository.store.blobs.store_file(write_file(tmp_path / "old state.json", "old"))
    old_style = replace(
        first,
        snapshot_id="20260101T130000-old",
        label="v1.1",
        parent_id=first.snapshot_id,
        manifest=FileManifest({**first.manifest.entries, nested: entry}),
    )
    repository.add_snapshot(old_style)
    current = write_file(song_project.folder / nested, "the inner project's own, newer")

    assert not get_working_status(repository).is_modified  # its absence counts for nothing
    restore_into_working_project(repository, first.snapshot_id)
    restore_into_working_project(repository, old_style.snapshot_id)
    assert current.read_text(encoding="utf-8") == "the inner project's own, newer"

    restore_as_copy(repository, old_style.snapshot_id, tmp_path / "Copy")
    assert not (tmp_path / "Copy" / nested).exists()


def test_a_missing_file_of_an_inner_projects_history_is_not_reported_missing(
    song_project: SongProject, repository: ProjectRepository, tmp_path: Path
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    version = add_version_with_inner_history(
        repository, first, "v1.1", pending={INNER_HISTORY_FILE: 25}
    )
    restore_into_working_project(repository, first.snapshot_id)

    restored = restore_into_working_project(repository, version.snapshot_id)
    copied = restore_as_copy(repository, version.snapshot_id, tmp_path / "Copy")

    assert restored.missing_files == ()
    assert copied.missing_files == ()


def test_a_restore_that_would_fill_the_drive_changes_nothing(
    song_project: SongProject,
    repository: ProjectRepository,
    two_versions: str,
    failing_disk: FailingDisk,
) -> None:
    before = read_folder(song_project.folder, skip=HISTORY_STORE_FOLDER_NAME)
    failing_disk.free_space(SPACE_LEFT_FREE_BYTES)
    with pytest.raises(NotEnoughSpaceError):
        restore_into_working_project(repository, two_versions)
    assert read_folder(song_project.folder, skip=HISTORY_STORE_FOLDER_NAME) == before


def test_a_copy_that_would_fill_its_drive_is_not_made(
    repository: ProjectRepository, two_versions: str, failing_disk: FailingDisk, tmp_path: Path
) -> None:
    failing_disk.free_space(SPACE_LEFT_FREE_BYTES)
    with pytest.raises(NotEnoughSpaceError):
        restore_as_copy(repository, two_versions, tmp_path / "Copy")
    assert not (tmp_path / "Copy").exists()
