from pathlib import Path

import pytest

from redawnance.errors import RedawnanceError
from redawnance.services.history.discard import DiscardPlan, discard_changes, plan_discard
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.working_status import get_working_status
from tests.builders.files import link_folder, write_file
from tests.builders.held_files import HeldFiles
from tests.builders.old_versions import INNER_HISTORY_FILE, add_version_with_inner_history
from tests.builders.projects import MAIN_SET_NAME, SongProject


class RecycleBin:
    """Keeps what is moved to it, as the real one does."""

    def __init__(self, refuses: set[Path] | None = None) -> None:
        self.kept: dict[Path, bytes] = {}
        self._refuses = refuses or set()

    def move(self, path: Path) -> None:
        if path in self._refuses:
            raise RedawnanceError("in use")
        self.kept[path] = path.read_bytes()
        path.unlink()


@pytest.fixture
def changed(song_project: SongProject, repository: ProjectRepository) -> SongProject:
    """v1.0, then: the set changed, the kick deleted, a new export."""
    create_snapshot(repository, "v1.0", "")
    song_project.save_set(tempo=96, track_names=["Drums", "Bass"])
    (song_project.folder / "Samples" / "kick.wav").unlink()
    write_file(song_project.folder / "Exports" / "Song.wav", b"mix")
    return song_project


def test_the_plan_says_what_comes_back_and_what_is_new(
    changed: SongProject, repository: ProjectRepository
) -> None:
    assert plan_discard(repository) == DiscardPlan(
        put_back=(MAIN_SET_NAME,),
        brought_back=("Samples/kick.wav",),
        new_files=("Exports/Song.wav",),
    )


def test_discarding_puts_the_folder_back_and_keeps_new_files_unless_chosen(
    changed: SongProject, repository: ProjectRepository
) -> None:
    changed_set = (changed.folder / MAIN_SET_NAME).read_bytes()
    bin_ = RecycleBin()
    result = discard_changes(repository, bin_.move)
    assert result.put_back == (MAIN_SET_NAME,)
    assert result.brought_back == ("Samples/kick.wav",)
    assert result.removed == ()
    assert (changed.folder / "Samples" / "kick.wav").read_bytes() == b"kick"
    assert (changed.folder / "Exports" / "Song.wav").is_file()  # new: stays
    assert bin_.kept == {changed.folder / MAIN_SET_NAME: changed_set}  # the old set, safe
    changes = get_working_status(repository).file_changes
    assert (changes.added, changes.removed, changes.modified) == (("Exports/Song.wav",), (), ())


def test_chosen_new_files_go_to_the_recycle_bin_and_empty_folders_with_them(
    changed: SongProject, repository: ProjectRepository
) -> None:
    bin_ = RecycleBin()
    result = discard_changes(repository, bin_.move, ["Exports/Song.wav"])
    assert result.removed == ("Exports/Song.wav",)
    assert not (changed.folder / "Exports").exists()
    assert not get_working_status(repository).is_modified


def test_discarding_keeps_nothing_in_the_history(
    changed: SongProject, repository: ProjectRepository
) -> None:
    before = len(repository.history_graph().snapshots_newest_first)
    discard_changes(repository, RecycleBin().move, ["Exports/Song.wav"])
    assert len(repository.history_graph().snapshots_newest_first) == before


def test_a_file_that_can_not_go_to_the_recycle_bin_is_left_as_it_was(
    changed: SongProject, repository: ProjectRepository
) -> None:
    set_path = changed.folder / MAIN_SET_NAME
    changed_set = set_path.read_bytes()
    result = discard_changes(repository, RecycleBin(refuses={set_path}).move)
    assert result.not_moved == (MAIN_SET_NAME,)
    assert set_path.read_bytes() == changed_set  # never overwritten without a copy kept
    assert (changed.folder / "Samples" / "kick.wav").is_file()  # the rest is done


def test_nothing_changes_while_the_daw_holds_a_file_it_would_change(
    changed: SongProject, repository: ProjectRepository, held_files: HeldFiles
) -> None:
    """Live holds a new recording open until the set closes."""
    export = changed.folder / "Exports" / "Song.wav"
    held_files.hold(export)
    with pytest.raises(RedawnanceError, match="Nothing was changed"):
        discard_changes(repository, RecycleBin().move, ["Exports/Song.wav"])
    assert not (changed.folder / "Samples" / "kick.wav").exists()


def test_without_a_version_there_is_nothing_to_go_back_to(tmp_path: Path) -> None:
    project = SongProject(tmp_path)
    repository = ProjectRepository.open(project.folder)
    with pytest.raises(RedawnanceError, match="no version"):
        plan_discard(repository)


def test_a_linked_folder_leading_out_of_the_project_stops_discarding_before_writing(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    elsewhere = song_project.folder.parent / "Elsewhere"
    elsewhere.mkdir()
    for name in ("kick.wav", "kick.wav.asd"):
        (song_project.folder / "Samples" / name).unlink()
    (song_project.folder / "Samples").rmdir()
    link_folder(song_project.folder / "Samples", elsewhere)

    with pytest.raises(RedawnanceError, match="outside the project folder"):
        discard_changes(repository, RecycleBin().move)

    assert list(elsewhere.iterdir()) == []


def test_discarding_never_touches_the_history_of_a_project_inside_this_one(
    song_project: SongProject, repository: ProjectRepository, tmp_path: Path
) -> None:
    first = create_snapshot(repository, "v1.0", "").snapshot
    old_state = repository.store.blobs.store_file(write_file(tmp_path / "state.json", "old"))
    add_version_with_inner_history(repository, first, "v1.1", {INNER_HISTORY_FILE: old_state})
    inner_history = write_file(
        song_project.folder / INNER_HISTORY_FILE, "the inner project's, newer"
    )
    song_project.save_set(tempo=96, track_names=["Drums"])  # a real change to discard
    recycle_bin = RecycleBin()

    plan = plan_discard(repository)
    discard_changes(repository, recycle_bin.move)

    assert INNER_HISTORY_FILE not in (*plan.put_back, *plan.brought_back, *plan.new_files)
    assert inner_history.read_text(encoding="utf-8") == "the inner project's, newer"
    assert song_project.folder / INNER_HISTORY_FILE not in recycle_bin.kept
    assert not get_working_status(repository).is_modified
