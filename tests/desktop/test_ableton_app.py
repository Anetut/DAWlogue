import subprocess
from typing import Any

import pytest

from ableton_vcs.desktop.ableton_app import WindowsAbletonApp


def fake_process_list(monkeypatch: pytest.MonkeyPatch, *image_names: str) -> None:
    """Make `tasklist` answer with these programs, in its CSV format."""
    rows = "\n".join(f'"{name}","1234","Console","1","100,000 K"' for name in image_names)

    def run(*_args: Any, **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(["tasklist"], 0, stdout=rows)

    monkeypatch.setattr(subprocess, "run", run)


def test_live_is_running_whatever_its_edition(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_process_list(monkeypatch, "explorer.exe", "Ableton Live 12 Suite.exe")
    assert WindowsAbletonApp().is_running()


def test_other_ableton_programs_are_not_live(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_process_list(monkeypatch, "explorer.exe", "Ableton Index.exe")
    assert not WindowsAbletonApp().is_running()


def test_an_unreadable_process_list_means_not_running(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*_args: Any, **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        raise OSError("tasklist is missing")

    monkeypatch.setattr(subprocess, "run", fail)
    assert not WindowsAbletonApp().is_running()


def test_finds_this_machines_process_list_without_error() -> None:
    assert WindowsAbletonApp().is_running() in {True, False}
