import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from redawnance.desktop.default_app import open_with_default_app
from redawnance.errors import RedawnanceError

SET_PATH = Path("Song Project/Song.als")


class FakeXdgOpen:
    """Stands in for subprocess.Popen: an xdg-open that exits with `exit_code`, or keeps running
    (exit_code None) while the program it started is busy."""

    def __init__(self, exit_code: int | None) -> None:
        self.exit_code = exit_code
        self.commands: list[list[str]] = []

    def __call__(self, command: list[str], **_kwargs: Any) -> "FakeXdgOpen":
        self.commands.append(command)
        return self

    def wait(self, timeout: float) -> int:
        if self.exit_code is None:
            raise subprocess.TimeoutExpired("xdg-open", timeout)
        return self.exit_code


def test_windows_opens_the_set_like_a_double_click(monkeypatch: pytest.MonkeyPatch) -> None:
    opened: list[Path] = []
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(os, "startfile", opened.append, raising=False)
    open_with_default_app(SET_PATH)
    assert opened == [SET_PATH]


def test_windows_without_a_program_for_sets_says_so(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(_path: Path) -> None:
        raise OSError("no application is associated")

    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(os, "startfile", fail, raising=False)
    with pytest.raises(RedawnanceError, match=r"no program here opens .als files"):
        open_with_default_app(SET_PATH)


def test_macos_uses_open(monkeypatch: pytest.MonkeyPatch) -> None:
    commands: list[list[str]] = []

    def run(command: list[str], **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        commands.append(command)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(subprocess, "run", run)
    open_with_default_app(SET_PATH)
    assert commands == [["open", str(SET_PATH)]]


def test_macos_without_a_program_for_sets_says_so(monkeypatch: pytest.MonkeyPatch) -> None:
    def run(command: list[str], **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(sys, "platform", "darwin")
    monkeypatch.setattr(subprocess, "run", run)
    with pytest.raises(RedawnanceError, match=r"no program here opens .als files"):
        open_with_default_app(SET_PATH)


@pytest.mark.parametrize(
    "exit_code",
    [
        pytest.param(0, id="xdg-open-done"),
        pytest.param(None, id="still-busy-starting-the-program"),
    ],
)
def test_linux_uses_xdg_open(monkeypatch: pytest.MonkeyPatch, exit_code: int | None) -> None:
    xdg_open = FakeXdgOpen(exit_code)
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(subprocess, "Popen", xdg_open)
    open_with_default_app(SET_PATH)
    assert xdg_open.commands == [["xdg-open", str(SET_PATH)]]


def test_linux_without_a_program_for_sets_says_so(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(subprocess, "Popen", FakeXdgOpen(exit_code=3))
    with pytest.raises(RedawnanceError, match=r"no program here opens .als files"):
        open_with_default_app(SET_PATH)


def test_linux_without_xdg_open_names_the_package(monkeypatch: pytest.MonkeyPatch) -> None:
    def missing(*_args: Any, **_kwargs: Any) -> None:
        raise FileNotFoundError("xdg-open")

    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(subprocess, "Popen", missing)
    with pytest.raises(RedawnanceError, match="xdg-utils"):
        open_with_default_app(SET_PATH)


def test_a_folder_that_cannot_be_opened_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(subprocess, "Popen", FakeXdgOpen(exit_code=4))
    with pytest.raises(RedawnanceError, match="Couldn't open 'logs'"):
        open_with_default_app(Path("ReDAWnance/logs"))
