from pathlib import Path

import pytest

from ableton_vcs.core.models.repository_state import RepositoryState
from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.storage.records.repository_state_file import RepositoryStateFile
from tests.builders.files import write_file


def test_missing_state_file_gives_empty_state(tmp_path: Path) -> None:
    assert RepositoryStateFile(tmp_path / "state.json").load() == RepositoryState()


def test_state_survives_save_and_load(tmp_path: Path) -> None:
    state_file = RepositoryStateFile(tmp_path / "state.json")
    state = (
        RepositoryState()
        .with_head("x")
        .with_branch_name("x", "album")
        .with_export_folder("C:/Exports")
    )
    state_file.save(state)
    assert state_file.load() == state


def test_damaged_state_file_raises(tmp_path: Path) -> None:
    write_file(tmp_path / "state.json", '{"schema_version": 1}')
    with pytest.raises(HistoryStoreError):
        RepositoryStateFile(tmp_path / "state.json").load()
