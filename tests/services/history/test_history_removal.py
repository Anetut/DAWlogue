import shutil
from pathlib import Path

import pytest

from redawnance.errors import RedawnanceError
from redawnance.services.history.history_removal import delete_project_history, plan_history_removal
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.app_session import AppSession
from redawnance.storage.app_settings_file import AppSettingsFile
from tests.builders.projects import SongProject


class FakeTrash:
    """Stands in for the Recycle Bin: moves what it gets into a folder of its own."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.trashed: list[Path] = []
        self.fails = False

    def move(self, path: Path) -> None:
        if self.fails:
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
