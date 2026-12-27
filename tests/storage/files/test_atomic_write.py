from pathlib import Path

from dawlogue.constants import REPLACED_FILE_SUFFIX
from dawlogue.storage.files.atomic_write import (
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
