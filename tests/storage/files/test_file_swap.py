import errno
from pathlib import Path
from typing import Any

import pytest

from redawnance.storage.files import file_swap
from redawnance.storage.files.atomic_write import write_bytes_atomically
from redawnance.storage.files.file_swap import replace_file
from tests.builders.files import write_file


@pytest.fixture
def waits(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Renames as on Windows; the waits between tries are noted, not slept."""
    waited: list[float] = []
    monkeypatch.setattr(file_swap, "_SYSTEM", "win32")
    monkeypatch.setattr(file_swap, "_wait", waited.append)
    return waited


def held_for(monkeypatch: pytest.MonkeyPatch, tries: int, error: OSError) -> None:
    """The first `tries` renames fail with `error`, as while another program holds the file."""
    real_replace = Path.replace
    failures = iter(range(tries))

    def replace(source: Path, target: Any) -> Path:
        if next(failures, None) is not None:
            raise error
        return real_replace(source, target)

    monkeypatch.setattr(Path, "replace", replace)


def access_denied() -> PermissionError:
    return PermissionError(errno.EACCES, "Access is denied")


def test_a_file_held_for_a_moment_is_replaced_once_it_is_let_go(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, waits: list[float]
) -> None:
    new = write_file(tmp_path / ".state.json.partial", "new")
    target = write_file(tmp_path / "state.json", "old")
    held_for(monkeypatch, 2, access_denied())  # an antivirus looking at it
    replace_file(new, target)
    assert target.read_text() == "new"
    assert not new.exists()
    assert len(waits) == 2


def test_a_file_held_for_longer_than_a_moment_is_a_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, waits: list[float]
) -> None:
    new = write_file(tmp_path / ".state.json.partial", "new")
    target = write_file(tmp_path / "state.json", "old")
    held_for(monkeypatch, 100, access_denied())
    with pytest.raises(PermissionError):
        replace_file(new, target)
    assert target.read_text() == "old"
    assert 0.5 < sum(waits) < 2  # about a second


def test_another_failure_is_not_waited_for(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, waits: list[float]
) -> None:
    new = write_file(tmp_path / "new", "new")
    held_for(monkeypatch, 1, OSError(errno.EIO, "Input/output error"))
    with pytest.raises(OSError, match="Input/output"):
        replace_file(new, tmp_path / "target")
    assert waits == []


def test_elsewhere_a_rename_is_tried_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, waits: list[float]
) -> None:
    monkeypatch.setattr(file_swap, "_SYSTEM", "linux")
    new = write_file(tmp_path / "new", "new")
    held_for(monkeypatch, 1, access_denied())
    with pytest.raises(PermissionError):
        replace_file(new, tmp_path / "target")
    assert waits == []


def test_a_history_file_written_while_it_is_held_for_a_moment_is_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, waits: list[float]
) -> None:
    """As state.json was, once, while a project's history started: every write goes through."""
    target = write_file(tmp_path / "state.json", "old")
    held_for(monkeypatch, 1, access_denied())
    write_bytes_atomically(target, b"new")
    assert target.read_bytes() == b"new"
    assert [path.name for path in tmp_path.iterdir()] == ["state.json"]  # no leftover
