from pathlib import Path

from ableton_vcs.storage.files.atomic_write import copy_file_atomically, write_bytes_atomically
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
