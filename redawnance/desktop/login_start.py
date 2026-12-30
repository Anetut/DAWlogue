"""Start ReDAWnance when the user logs in to the computer, minimized, the way each system does it:

- Windows: a value in the user's own Run key (no administrator rights needed);
- macOS: a LaunchAgent file in ~/Library/LaunchAgents, read at the next login;
- Linux: a .desktop file in ~/.config/autostart.

Whether it is on is read from there each time, not remembered by ReDAWnance: the user can also turn
it off in the system's own settings (Task Manager, Startup apps, on Windows).
"""

import contextlib
import plistlib
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from redawnance.constants import APP_NAME
from redawnance.errors import RedawnanceError
from redawnance.texts import texts

MINIMIZED_ARGUMENT = "--minimized"
WINDOWS_RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_MACOS_AGENT_LABEL = "app.redawnance"


def own_start_command() -> list[str]:
    """How this ReDAWnance is started: the packaged app itself, or Python running the package."""
    if getattr(sys, "frozen", False):
        return [sys.executable, MINIMIZED_ARGUMENT]
    return [sys.executable, "-m", "redawnance", MINIMIZED_ARGUMENT]


class SystemLoginStart:
    """Implements api.ports.LoginStart."""

    def __init__(
        self,
        command: Sequence[str] | None = None,
        platform: str = sys.platform,
        home: Path | None = None,
        windows_run_key: str = WINDOWS_RUN_KEY,
    ) -> None:
        self._command = list(command or own_start_command())
        self._platform = platform
        self._home = home or Path.home()
        self._windows_run_key = windows_run_key

    @property
    def is_available(self) -> bool:
        return self._platform in ("win32", "darwin", "linux")

    def is_enabled(self) -> bool:
        if self._platform == "win32":
            return self._read_run_value() is not None
        return self._start_file().is_file()

    def set_enabled(self, enabled: bool) -> None:
        try:
            if self._platform == "win32":
                self._write_run_value(enabled)
            elif enabled:
                self._write_start_file()
            else:
                self._start_file().unlink(missing_ok=True)
        except OSError as error:
            raise RedawnanceError(texts().app.cannot_change_login_start(error)) from error

    def _start_file(self) -> Path:
        if self._platform == "darwin":
            return self._home / "Library" / "LaunchAgents" / f"{_MACOS_AGENT_LABEL}.plist"
        return self._home / ".config" / "autostart" / "redawnance.desktop"

    def _write_start_file(self) -> None:
        path = self._start_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        if self._platform == "darwin":
            agent = {
                "Label": _MACOS_AGENT_LABEL,
                "ProgramArguments": self._command,
                "RunAtLoad": True,
            }
            path.write_bytes(plistlib.dumps(agent))
        else:
            command = " ".join(_quoted_for_desktop_file(part) for part in self._command)
            path.write_text(
                f"[Desktop Entry]\nType=Application\nName={APP_NAME}\nExec={command}\n"
                "X-GNOME-Autostart-enabled=true\n",
                encoding="utf-8",
            )

    def _read_run_value(self) -> str | None:
        return _read_run_value(self._windows_run_key)

    def _write_run_value(self, enabled: bool) -> None:
        _write_run_value(
            self._windows_run_key, subprocess.list2cmdline(self._command) if enabled else None
        )


def _quoted_for_desktop_file(part: str) -> str:
    """The Exec line of a .desktop file: parts with spaces in double quotes."""
    if not any(character in part for character in ' "\\'):
        return part
    escaped = part.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


# Defined per system, so mypy checking on another system skips winreg, which exists only here.
if sys.platform == "win32":
    import winreg

    def _read_run_value(run_key: str) -> str | None:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, run_key) as key:
                value, _ = winreg.QueryValueEx(key, APP_NAME)
        except FileNotFoundError:
            return None
        return str(value)

    def _write_run_value(run_key: str, command: str | None) -> None:
        """None removes the value (turning it off)."""
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, run_key, 0, winreg.KEY_SET_VALUE) as key:
            if command is not None:
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, command)
            else:
                with contextlib.suppress(FileNotFoundError):  # already off
                    winreg.DeleteValue(key, APP_NAME)

else:

    def _read_run_value(run_key: str) -> str | None:
        return None

    def _write_run_value(run_key: str, command: str | None) -> None:
        raise OSError("The Run key exists only on Windows")
