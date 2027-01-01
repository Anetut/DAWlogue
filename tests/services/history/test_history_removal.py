import shutil
from pathlib import Path

import pytest

from redawnance.errors import RedawnanceError
from redawnance.services.history.history_removal import (
    delete_histories,
    delete_project_history,
    plan_histories_removal,
    plan_history_removal,
)
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.app_session import AppSession
from redawnance.storage.app_settings_file import AppSettingsFile
from redawnance.storage.files.project_lock import ProjectLock
from tests.builders.projects import SongProject


class FakeTrash:
    """Stands in for the Recycle Bin: moves what it gets into a folder of its own."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.trashed: list[Path] = []
        self.fails = False
        self.fails_for: set[Path] = set()  # like a history with a file another program holds

    def move(self, path: Path) -> None:
        if self.fails or path in self.fails_for:
            raise RedawnanceError("Nothing was deleted: it could not be moved.")
        self.trashed.append(path)
        shutil.move(path, self.folder / path.name)


@pytest.fixture
def trash(tmp_path: Path) -> FakeTrash:
    folder = tmp_path / "Recycle Bin"
    folder.mkdir()
    return FakeTrash(folder)


@pytest.fixture
def session(tmp_path: Path, song_project: SongProject) -> AppSession:
    session = AppSession(AppSettingsFile(tmp_path / "settings.json"))
    session.open_project(song_project.folder)
    create_snapshot(session.repository, "v1.0", "")
    return session


def test_plan_counts_the_versions_and_stored_bytes(session: AppSession) -> None:
    plan = plan_history_removal(session.repository)
    assert plan.project_name == "Song Project"
    assert plan.version_count == 1
    assert plan.stored_bytes > 0


def test_moves_only_the_history_to_the_trash_and_closes(
    session: AppSession, song_project: SongProject, trash: FakeTrash
) -> None:
    project_files = sorted(path.name for path in song_project.folder.iterdir())
    assert delete_project_history(session, trash.move) == "Song Project"
    assert trash.trashed == [song_project.folder / ".redawnance"]
    assert sorted(path.name for path in song_project.folder.iterdir()) == [
        name for name in project_files if name != ".redawnance"
    ]
    assert not session.has_open_project
    assert session.recent_projects() == []
    assert session.known_projects() == []  # Find projects no longer lists it as opened here


def test_the_project_can_start_a_new_history_afterwards(
    session: AppSession, song_project: SongProject, trash: FakeTrash
) -> None:
    delete_project_history(session, trash.move)
    session.open_project(song_project.folder)
    assert session.repository.history_graph().is_empty
    session.shut_down()


def test_when_the_trash_fails_nothing_changes(
    session: AppSession, song_project: SongProject, trash: FakeTrash
) -> None:
    trash.fails = True
    with pytest.raises(RedawnanceError, match="Nothing was deleted"):
        delete_project_history(session, trash.move)
    assert session.has_open_project  # opened again, as before
    assert [
        snapshot.label for snapshot in session.repository.history_graph().snapshots_newest_first
    ] == ["v1.0"]
    assert [project.folder for project in session.recent_projects()] == [song_project.folder]
    session.shut_down()


@pytest.fixture
def other_project(tmp_path: Path, session: AppSession, song_project: SongProject) -> SongProject:
    """A second project with a history; the first one is open again afterwards."""
    other = SongProject(tmp_path / "Other")
    session.open_project(other.folder)
    session.open_project(song_project.folder)
    return other


def test_plan_of_several_counts_each_without_opening_it(
    session: AppSession, song_project: SongProject, other_project: SongProject
) -> None:
    plans = plan_histories_removal(
        session, [song_project.folder, other_project.folder, song_project.folder]
    )
    assert [plan.project_folder for plan in plans] == [song_project.folder, other_project.folder]
    assert [plan.version_count for plan in plans] == [1, 0]  # the session makes no start
    assert plans[0].stored_bytes > 0
    assert [plan.why_kept for plan in plans] == [None, None]
    assert [plan.is_open_here for plan in plans] == [True, False]
    session.shut_down()


def test_plan_says_why_a_history_stays(
    session: AppSession, tmp_path: Path, other_project: SongProject
) -> None:
    no_history = tmp_path / "No history"
    no_history.mkdir()
    other_window = ProjectLock.acquire(other_project.folder / ".redawnance")
    try:
        plans = plan_histories_removal(session, [no_history, other_project.folder])
    finally:
        other_window.release()
    assert [plan.why_kept for plan in plans] == [
        "No history here any more",
        "Open in another ReDAWnance window",
    ]
    session.shut_down()


def test_deletes_several_closes_the_open_one_and_forgets_them(
    session: AppSession, song_project: SongProject, other_project: SongProject, trash: FakeTrash
) -> None:
    removal = delete_histories(session, [song_project.folder, other_project.folder], trash.move)
    assert removal.deleted_folders == [song_project.folder, other_project.folder]
    assert (removal.kept, removal.closed_open_project) == ([], True)
    assert trash.trashed == [
        song_project.folder / ".redawnance",
        other_project.folder / ".redawnance",
    ]
    assert (song_project.folder / "Song.als").is_file()
    assert not session.has_open_project
    assert session.known_projects() == []
    assert session.recent_projects() == []


def test_one_that_cant_go_stays_and_the_others_go(
    session: AppSession, song_project: SongProject, other_project: SongProject, trash: FakeTrash
) -> None:
    trash.fails_for = {song_project.folder / ".redawnance"}
    removal = delete_histories(session, [song_project.folder, other_project.folder], trash.move)
    assert removal.deleted_folders == [other_project.folder]
    assert [(kept.project_name, kept.reason) for kept in removal.kept] == [
        ("Song Project", "Nothing was deleted: it could not be moved.")
    ]
    assert not removal.closed_open_project  # its history stayed, so it is open again
    assert session.open_project_folder == song_project.folder
    assert [project.folder for project in session.known_projects()] == [song_project.folder]
    session.shut_down()


def test_a_project_open_elsewhere_is_left_alone(
    session: AppSession, other_project: SongProject, trash: FakeTrash
) -> None:
    other_window = ProjectLock.acquire(other_project.folder / ".redawnance")
    try:
        removal = delete_histories(session, [other_project.folder], trash.move)
    finally:
        other_window.release()
    assert removal.deleted_folders == []
    assert [kept.reason for kept in removal.kept] == ["Open in another ReDAWnance window"]
    assert trash.trashed == []
    assert session.has_open_project  # another project, untouched
    session.shut_down()


def test_a_project_opened_elsewhere_after_the_plan_is_left_alone(
    session: AppSession, song_project: SongProject, other_project: SongProject, trash: FakeTrash
) -> None:
    other_windows: list[ProjectLock] = []

    def move_while_another_window_opens_the_other(path: Path) -> None:
        if not other_windows:  # during the first move, after the plan was made
            other_windows.append(ProjectLock.acquire(other_project.folder / ".redawnance"))
        trash.move(path)

    try:
        removal = delete_histories(
            session,
            [song_project.folder, other_project.folder],
            move_while_another_window_opens_the_other,
        )
    finally:
        for lock in other_windows:
            lock.release()
    assert removal.deleted_folders == [song_project.folder]
    assert [kept.reason for kept in removal.kept] == ["Open in another ReDAWnance window"]
    assert trash.trashed == [song_project.folder / ".redawnance"]
    assert (other_project.folder / ".redawnance").is_dir()
    assert [project.folder for project in session.known_projects()] == [other_project.folder]
