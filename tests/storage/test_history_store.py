import sys
from pathlib import Path

import pytest

from ableton_vcs.storage.history_store import HistoryStore

_FILE_ATTRIBUTE_HIDDEN = 0x2


def test_history_folder_is_created_inside_project(tmp_path: Path) -> None:
    HistoryStore.open_or_create(tmp_path)
    assert (tmp_path / ".ableton-vcs").is_dir()


def test_opening_again_reuses_the_existing_history(tmp_path: Path) -> None:
    first = HistoryStore.open_or_create(tmp_path)
    first.state_file.save(first.state_file.load().with_head("x"))
    assert HistoryStore.open_or_create(tmp_path).state_file.load().head_snapshot_id == "x"


@pytest.mark.skipif(sys.platform != "win32", reason="the hidden attribute only exists on Windows")
def test_history_folder_is_hidden_in_explorer(tmp_path: Path) -> None:
    HistoryStore.open_or_create(tmp_path)
    if sys.platform == "win32":  # tells mypy that windll exists here
        import ctypes

        attributes = ctypes.windll.kernel32.GetFileAttributesW(str(tmp_path / ".ableton-vcs"))
        assert attributes & _FILE_ATTRIBUTE_HIDDEN
