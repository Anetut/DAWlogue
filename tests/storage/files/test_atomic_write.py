import os
import sys
from pathlib import Path

import pytest

from redawnance.constants import REPLACED_FILE_SUFFIX
from redawnance.storage.files.atomic_write import (
    copy_file_atomically,
    create_temporary_sibling,
    is_temporary_sibling_name,
    write_bytes_atomically,
)
from tests.builders.files import write_file


def test_write_replaces_content_and_leaves_no_temporary_files(tmp_path: Path) -> None:
    target = write_file(tmp_path / "state.json", "old")
    write_bytes_atomically(target, b"new")
    assert target.read_bytes() == b"new"
    assert [path.name for path in tmp_path.iterdir()] == ["state.json"]


def test_copy_creates_missing_folders(tmp_path: Path) -> None:
    source = write_file(tmp_path / "kick.wav", b"kick")
    target = tmp_path / "restored" / "Samples" / "kick.wav"
    copy_file_atomically(source, target)
    assert target.read_bytes() == b"kick"


@pytest.mark.parametrize(
    "name",
    [
        pytest.param("n" * 240 + ".wav", id="long"),
        pytest.param("é" * 120 + ".wav", id="long in bytes"),  # 244 of the 255 bytes on macOS
        pytest.param("🎹" * 15 + ".als", id="cut between characters"),
    ],
)
def test_a_long_name_still_gets_a_temporary_sibling_that_fits(tmp_path: Path, name: str) -> None:
    sibling = create_temporary_sibling(tmp_path / name)  # a name too long fails to be made
    assert len(sibling.name.encode()) <= 60
    assert sibling.name.startswith(f".{name[:10]}")
    assert is_temporary_sibling_name(sibling.name)


def test_a_temporary_sibling_is_new_hidden_and_recognized_as_the_apps_own(tmp_path: Path) -> None:
    target = tmp_path / "Song.als"
    siblings = [
        create_temporary_sibling(target),
        create_temporary_sibling(target, REPLACED_FILE_SUFFIX),
    ]
    assert len(set(siblings)) == 2
    assert all(path.is_file() and path.name.startswith(".Song.als.") for path in siblings)
    assert all(is_temporary_sibling_name(path.name) for path in siblings)
    assert not is_temporary_sibling_name(".Song.als.partial")


@pytest.mark.skipif(
    sys.platform in ("win32", "darwin"),
    reason="Windows stores names as UTF-16, and macOS takes only valid UTF-8 names",
)
def test_a_name_that_is_no_valid_utf8_gets_a_temporary_sibling_too(tmp_path: Path) -> None:
    name = os.fsdecode(b"\xff\xfe" * 100 + b".wav")  # bytes as an old system or a zip wrote them
    target = write_file(tmp_path / name, b"take")
    sibling = create_temporary_sibling(target)
    assert len(os.fsencode(sibling.name)) <= 60
    assert os.fsencode(sibling.name).startswith(b".\xff\xfe")
    assert is_temporary_sibling_name(sibling.name)
