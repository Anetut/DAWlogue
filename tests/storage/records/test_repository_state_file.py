import json
import sys
from pathlib import Path

import pytest

from redawnance.core.models.repository_state import RepositoryState
from redawnance.errors import HistoryFromNewerAppError, HistoryStoreError
from redawnance.storage.records.repository_state_file import RepositoryStateFile
from tests.builders.files import write_file


def test_missing_state_file_gives_empty_state(tmp_path: Path) -> None:
    assert RepositoryStateFile(tmp_path / "state.json").load() == RepositoryState()


def test_state_survives_save_and_load(tmp_path: Path) -> None:
    state_file = RepositoryStateFile(tmp_path / "state.json")
    state = (
        RepositoryState()
        .with_head("x")
        .with_daw_id("ableton-live")
        .with_branch_layout(continues_at={"a": "x"}, branch_names={"x": "album"})
        .with_history_id("3fa9c01b5e7d2a46")
        .with_start_finished()
    )
    state_file.save(state)
    assert state_file.load() == state


def test_a_project_s_own_export_folder_is_kept_and_one_that_does_not_fit_is_dropped(
    tmp_path: Path,
) -> None:
    state_file = RepositoryStateFile(tmp_path / "state.json")
    state_file.save(RepositoryState().with_export_folder("Mixes/Final"))
    assert state_file.load().export_folder == "Mixes/Final"
    write_file(
        tmp_path / "state.json",
        '{"schema_version": 1, "head_snapshot_id": null, "branch_names": {}, '
        '"mix_export_folder": "../outside"}',
    )
    assert state_file.load().export_folder is None


def test_damaged_state_file_raises(tmp_path: Path) -> None:
    write_file(tmp_path / "state.json", '{"schema_version": 1}')
    with pytest.raises(HistoryStoreError):
        RepositoryStateFile(tmp_path / "state.json").load()


def test_state_from_older_versions_with_an_export_folder_still_loads(tmp_path: Path) -> None:
    write_file(
        tmp_path / "state.json",
        '{"schema_version": 1, "head_snapshot_id": "x", "branch_names": {}, "export_folder": "D"}',
    )
    assert RepositoryStateFile(tmp_path / "state.json").load() == RepositoryState().with_head("x")


def test_state_from_a_newer_app_is_refused(tmp_path: Path) -> None:
    write_file(
        tmp_path / "state.json",
        '{"schema_version": 99, "head_snapshot_id": null, "branch_names": {}}',
    )
    with pytest.raises(HistoryFromNewerAppError):
        RepositoryStateFile(tmp_path / "state.json").load()


@pytest.mark.parametrize(
    "state",
    [
        pytest.param({"head_snapshot_id": 5, "branch_names": {}}, id="a number for the head"),
        pytest.param({"head_snapshot_id": None, "branch_names": ["main"]}, id="a list of names"),
        pytest.param({"head_snapshot_id": None, "branch_names": {"a": 1}}, id="a number as a name"),
        pytest.param(
            {"head_snapshot_id": None, "branch_names": {}, "continues_at": "x"}, id="text as forks"
        ),
    ],
)
def test_a_state_file_of_the_wrong_shape_is_damaged(tmp_path: Path, state: object) -> None:
    write_file(tmp_path / "state.json", json.dumps(state))
    with pytest.raises(HistoryStoreError):
        RepositoryStateFile(tmp_path / "state.json").load()


@pytest.mark.parametrize(
    ("outside", "is_outside_here"),
    [
        # A drive is a place outside the project on Windows only; elsewhere "C:" is just a name,
        # a folder inside the project.
        pytest.param("C:/", sys.platform == "win32", id="a whole drive"),
        pytest.param("D:/Bounces", sys.platform == "win32", id="a folder on another computer"),
        pytest.param("/Users/someone/Music", True, id="a home folder"),
    ],
)
def test_an_export_folder_outside_the_project_is_never_taken_from_its_history(
    tmp_path: Path, outside: str, is_outside_here: bool
) -> None:
    write_file(
        tmp_path / "state.json",
        json.dumps(
            {
                "schema_version": 1,
                "head_snapshot_id": None,
                "branch_names": {},
                "mix_export_folder": outside,
            }
        ),
    )
    loaded = RepositoryStateFile(tmp_path / "state.json").load().export_folder
    assert loaded == (None if is_outside_here else outside)
