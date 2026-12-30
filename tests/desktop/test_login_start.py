import contextlib
import plistlib
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from redawnance.desktop.login_start import MINIMIZED_ARGUMENT, SystemLoginStart, own_start_command

COMMAND = ["C:/Program Files/ReDAWnance/ReDAWnance.exe", MINIMIZED_ARGUMENT]
TEST_RUN_KEY = r"Software\ReDAWnanceTests\Run"  # never the real Run key


def test_starts_minimized_with_the_same_program_that_runs_now() -> None:
    command = own_start_command()
    assert command[0] == sys.executable
    assert command[-1] == MINIMIZED_ARGUMENT


def test_on_a_mac_a_launch_agent_starts_it_at_login(tmp_path: Path) -> None:
    login_start = SystemLoginStart(COMMAND, "darwin", tmp_path)
    assert not login_start.is_enabled()
    login_start.set_enabled(True)
    agent_file = tmp_path / "Library" / "LaunchAgents" / "app.redawnance.plist"
    agent = plistlib.loads(agent_file.read_bytes())
    assert (agent["ProgramArguments"], agent["RunAtLoad"]) == (COMMAND, True)
    assert login_start.is_enabled()
    login_start.set_enabled(False)
    assert not agent_file.exists()
    login_start.set_enabled(False)  # already off: nothing to do


def test_on_linux_an_autostart_entry_starts_it_at_login(tmp_path: Path) -> None:
    login_start = SystemLoginStart(COMMAND, "linux", tmp_path)
    login_start.set_enabled(True)
    entry = (tmp_path / ".config" / "autostart" / "redawnance.desktop").read_text(encoding="utf-8")
    assert 'Exec="C:/Program Files/ReDAWnance/ReDAWnance.exe" --minimized' in entry
    assert login_start.is_enabled()


def test_is_offered_only_where_it_knows_how(tmp_path: Path) -> None:
    assert SystemLoginStart(COMMAND, "win32", tmp_path).is_available
    assert not SystemLoginStart(COMMAND, "sunos5", tmp_path).is_available


# Only on Windows: there mypy checks the registry calls, elsewhere it skips them like pytest does.
if sys.platform == "win32":
    import winreg

    def _remove_test_keys() -> None:
        for key in (TEST_RUN_KEY, r"Software\ReDAWnanceTests"):
            with contextlib.suppress(FileNotFoundError):
                winreg.DeleteKey(winreg.HKEY_CURRENT_USER, key)

    @pytest.fixture
    def test_run_key() -> Iterator[str]:
        """An empty test key: cleared before too, so a leftover from an earlier run can't count."""
        _remove_test_keys()
        yield TEST_RUN_KEY
        _remove_test_keys()

    def test_on_windows_a_run_value_starts_it_at_login(test_run_key: str, tmp_path: Path) -> None:
        login_start = SystemLoginStart(COMMAND, "win32", tmp_path, windows_run_key=test_run_key)
        assert not login_start.is_enabled()
        login_start.set_enabled(True)
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, test_run_key) as key:
            value, _ = winreg.QueryValueEx(key, "ReDAWnance")
        assert value == '"C:/Program Files/ReDAWnance/ReDAWnance.exe" --minimized'
        assert login_start.is_enabled()
        login_start.set_enabled(False)
        assert not login_start.is_enabled()
        login_start.set_enabled(False)  # already off: nothing to do
