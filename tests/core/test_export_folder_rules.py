from pathlib import Path

import pytest

from redawnance.core.export_folder_rules import (
    is_inside_project,
    is_well_formed,
    kept_export_folder,
)

PROJECT = Path("/music/Song Project").resolve()
TAKEN = {"Samples", "Backup", ".redawnance"}


@pytest.mark.parametrize(
    ("chosen", "kept"),
    [
        pytest.param(PROJECT / "Exports", "Exports", id="inside: kept relative"),
        pytest.param(PROJECT / "Mixes" / "Final", "Mixes/Final", id="deeper inside"),
        pytest.param(PROJECT.parent / "Bounces", str(PROJECT.parent / "Bounces"), id="outside"),
        pytest.param(PROJECT, None, id="the project folder"),
        pytest.param(PROJECT.parent, None, id="a folder the project is in"),
        pytest.param(PROJECT / "samples" / "Mixes", None, id="in the DAW's own folder"),
    ],
)
def test_how_a_picked_folder_is_kept(chosen: Path, kept: str | None) -> None:
    assert kept_export_folder(chosen, PROJECT, TAKEN) == kept


def test_relative_folders_lie_inside_and_absolute_ones_outside() -> None:
    assert is_inside_project("Mixes/Final")
    assert not is_inside_project(str(PROJECT.parent / "Bounces"))


@pytest.mark.parametrize("kept", ["", "  ", "../outside", "Mixes/../.."])
def test_a_kept_folder_read_back_that_leaves_the_project_is_not_well_formed(kept: str) -> None:
    assert not is_well_formed(kept)
