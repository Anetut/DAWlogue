from pathlib import Path

from redawnance.constants import HISTORY_STORE_FOLDER_NAME
from redawnance.daws.ableton.ableton_live import AbletonLive
from redawnance.services.project.project_search import ProjectSearch
from tests.builders.files import write_file


def test_searches_in_the_background_and_reports_what_it_found(tmp_path: Path) -> None:
    write_file(tmp_path / "Song Project" / "Song.als", b"set")
    (tmp_path / "Song Project" / HISTORY_STORE_FOLDER_NAME).mkdir()
    search = ProjectSearch((AbletonLive(),))
    started = search.start(tmp_path)
    assert started.folder == tmp_path
    search.wait(timeout=10)
    progress = search.progress()
    assert not progress.is_running
    assert not progress.was_cancelled
    assert progress.folders_looked_at >= 1
    assert [(found.folder.name, found.has_history) for found in progress.found] == [
        ("Song Project", True)
    ]


def test_a_new_search_replaces_the_one_before(tmp_path: Path) -> None:
    write_file(tmp_path / "first" / "A Project" / "A.als", b"set")
    write_file(tmp_path / "second" / "B Project" / "B.als", b"set")
    search = ProjectSearch((AbletonLive(),))
    search.start(tmp_path / "first")
    search.start(tmp_path / "second")
    search.wait(timeout=10)
    assert [found.folder.name for found in search.progress().found] == ["B Project"]


def test_cancelling_says_so(tmp_path: Path) -> None:
    search = ProjectSearch((AbletonLive(),))
    search.start(tmp_path)
    search.cancel()
    search.wait(timeout=10)
    assert not search.progress().is_running
