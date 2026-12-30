import logging
import os
import sys
from pathlib import Path

import pytest

from redawnance.storage.files.staged_changes import ChangesPartlyAppliedError, StagedFileChanges
from tests.builders.failing_disk import FailingDisk, putting_back_to, swapping_in_to
from tests.builders.files import read_folder, write_file


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    write_file(tmp_path / "folder" / "a.txt", "old a")
    write_file(tmp_path / "folder" / "b.txt", "old b")
    write_file(tmp_path / "folder" / "gone.txt", "gone")
    return tmp_path / "folder"


@pytest.fixture
def sources(tmp_path: Path) -> Path:
    write_file(tmp_path / "sources" / "a.txt", "new a")
    write_file(tmp_path / "sources" / "b.txt", "new b")
    return tmp_path / "sources"


def stage_all(changes: StagedFileChanges, sources: Path) -> None:
    changes.remove("gone.txt")
    changes.write_copy(sources / "a.txt", "a.txt")
    changes.write_copy(sources / "b.txt", "b.txt")
    changes.write_copy(sources / "a.txt", "New/Deeper/c.txt")


def apply_all(folder: Path, sources: Path) -> None:
    with StagedFileChanges(folder) as changes:
        stage_all(changes, sources)
        changes.apply()


def test_applying_writes_and_removes_everything_and_leaves_nothing_behind(
    folder: Path, sources: Path
) -> None:
    apply_all(folder, sources)
    assert read_folder(folder) == {
        "a.txt": b"new a",
        "b.txt": b"new b",
        "New/Deeper/c.txt": b"new a",
    }


def test_nothing_changes_until_applied_and_leaving_without_applying_cleans_up(
    folder: Path, sources: Path
) -> None:
    before = read_folder(folder)
    with StagedFileChanges(folder) as changes:
        stage_all(changes, sources)
        assert {path for path in read_folder(folder) if not path.startswith(".")} >= set(before)
    assert read_folder(folder) == before
    assert not (folder / "New").exists()


def test_a_copy_that_fails_leaves_the_folder_as_it_was(
    folder: Path, sources: Path, failing_disk: FailingDisk
) -> None:
    before = read_folder(folder)
    failing_disk.fail_copies(lambda _source, target: target.name.startswith(".c.txt."))
    with pytest.raises(OSError, match="No space"):
        apply_all(folder, sources)
    assert read_folder(folder) == before
    assert not (folder / "New").exists()


def test_a_rename_that_fails_undoes_the_ones_before_it(
    folder: Path, sources: Path, failing_disk: FailingDisk
) -> None:
    before = read_folder(folder)
    failing_disk.fail_renames(swapping_in_to(folder / "b.txt"))
    with pytest.raises(OSError, match="Input/output"):
        apply_all(folder, sources)
    assert read_folder(folder) == before


def test_when_undoing_fails_too_the_old_file_waits_next_to_its_place(
    folder: Path, sources: Path, failing_disk: FailingDisk
) -> None:
    failing_disk.fail_renames(
        lambda source, target: (
            swapping_in_to(folder / "b.txt")(source, target)
            or putting_back_to(folder / "a.txt")(source, target)
        )
    )
    with pytest.raises(ChangesPartlyAppliedError):
        apply_all(folder, sources)
    contents = read_folder(folder)
    assert contents["b.txt"] == b"old b"
    assert contents["gone.txt"] == b"gone"
    assert [content for path, content in contents.items() if path.endswith(".replaced")] == [
        b"old a"
    ]


def test_an_old_file_that_cannot_be_deleted_after_applying_is_only_a_leftover(
    folder: Path, sources: Path, failing_disk: FailingDisk, caplog: pytest.LogCaptureFixture
) -> None:
    failing_disk.fail_deletes(lambda path: path.name.startswith(".a.txt."))
    with caplog.at_level(logging.WARNING):
        apply_all(folder, sources)  # no error: every new file is in place
    contents = read_folder(folder)
    assert (contents["a.txt"], contents["b.txt"]) == (b"new a", b"new b")
    assert [content for path, content in contents.items() if path.endswith(".replaced")] == [
        b"old a"
    ]
    assert "could not be deleted" in caplog.text


def test_a_file_with_a_name_as_long_as_allowed_is_replaced(tmp_path: Path) -> None:
    name = "é" * 120 + ".wav"  # 244 bytes: room for no longer temporary name on macOS or Linux
    write_file(tmp_path / "folder" / name, "old")
    source = write_file(tmp_path / "new.wav", "new")
    with StagedFileChanges(tmp_path / "folder") as changes:
        changes.write_copy(source, name)
        changes.apply()
    assert read_folder(tmp_path / "folder") == {name: b"new"}


@pytest.mark.skipif(
    sys.platform in ("win32", "darwin"),
    reason="Windows stores names as UTF-16, and macOS takes only valid UTF-8 names",
)
def test_a_file_whose_name_is_no_valid_utf8_is_replaced(tmp_path: Path) -> None:
    name = os.fsdecode(b"\xe9" * 240 + b".wav")  # Latin-1 accents, 244 bytes
    write_file(tmp_path / "folder" / name, "old")
    source = write_file(tmp_path / "new.wav", "new")
    with StagedFileChanges(tmp_path / "folder") as changes:
        changes.write_copy(source, name)
        changes.apply()
    assert read_folder(tmp_path / "folder") == {name: b"new"}
