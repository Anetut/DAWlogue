import sys
from pathlib import Path

import pytest

from redawnance.errors import HistoryStoreError
from redawnance.storage.history_store import HistoryStore
from tests.builders.files import link_folder, read_folder, write_file

_FILE_ATTRIBUTE_HIDDEN = 0x2


def test_history_folder_is_created_inside_project(tmp_path: Path) -> None:
    HistoryStore.open_or_create(tmp_path)
    assert (tmp_path / ".redawnance").is_dir()


def test_opening_again_reuses_the_existing_history(tmp_path: Path) -> None:
    first = HistoryStore.open_or_create(tmp_path)
    first.state_file.save(first.state_file.load().with_head("x"))
    assert HistoryStore.open_or_create(tmp_path).state_file.load().head_snapshot_id == "x"


@pytest.mark.skipif(sys.platform != "win32", reason="the hidden attribute only exists on Windows")
def test_history_folder_is_hidden_in_explorer(tmp_path: Path) -> None:
    HistoryStore.open_or_create(tmp_path)
    if sys.platform == "win32":  # tells mypy that windll exists here
        import ctypes

        attributes = ctypes.windll.kernel32.GetFileAttributesW(str(tmp_path / ".redawnance"))
        assert attributes & _FILE_ATTRIBUTE_HIDDEN


@pytest.mark.parametrize(
    "linked",
    [
        pytest.param(".redawnance", id="the history folder"),
        pytest.param(".redawnance/objects", id="the stored files"),
        pytest.param(".redawnance/objects/incoming", id="copies on their way in"),
        pytest.param(".redawnance/snapshots", id="the records"),
    ],
)
def test_a_history_with_a_linked_folder_is_not_opened_and_nothing_is_written(
    tmp_path: Path, linked: str
) -> None:
    project = tmp_path / "Song Project"
    elsewhere = write_file(tmp_path / "Elsewhere" / "taxes.pdf", b"someone's taxes").parent
    (project / linked).parent.mkdir(parents=True)
    link_folder(project / linked, elsewhere)
    before = read_folder(project)

    with pytest.raises(HistoryStoreError, match=rf"{linked} is a link"):
        HistoryStore.open_or_create(project)

    assert read_folder(elsewhere) == {"taxes.pdf": b"someone's taxes"}
    assert read_folder(project) == before
