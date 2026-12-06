"""Ableton Live as seen from the system: is it running, and open a set in it."""

import csv
import subprocess
import sys
from pathlib import Path

from ableton_vcs.desktop.default_app import open_with_default_app

# On Windows (and under Wine on Linux) Live's program is named after its edition: "Ableton Live
# 12 Suite.exe", "Ableton Live 10 Standard.exe". Other Ableton programs ("Ableton Index.exe") do
# not count.
_LIVE_PROGRAM_NAME_PREFIX = "ableton live"
# On macOS every edition's program is ".../Ableton Live 12 Suite.app/Contents/MacOS/Live".
_MACOS_LIVE_PROGRAM_SUFFIX = ".app/contents/macos/live"


class AbletonLiveApp:
    """Implements api.ports.AbletonApp."""

    def is_running(self) -> bool:
        try:
            process_list = _list_processes()
        except (OSError, subprocess.CalledProcessError):
            return False  # unknown: the app then just skips the "Live is open" advice
        return is_live_in_process_list(process_list, sys.platform)

    def open_set(self, set_path: Path) -> None:
        """Like a double-click: starts Live, or makes the running Live switch to this set."""
        open_with_default_app(set_path)


def is_live_in_process_list(process_list: str, platform: str) -> bool:
    """Read the output of _list_processes() for this platform."""
    if platform == "win32":
        return any(
            row and _is_live_program_name(row[0]) for row in csv.reader(process_list.splitlines())
        )
    if platform == "darwin":
        return any(
            line.strip().lower().endswith(_MACOS_LIVE_PROGRAM_SUFFIX)
            for line in process_list.splitlines()
        )
    return any(_is_live_under_wine(line) for line in process_list.splitlines())


def _list_processes() -> str:
    """Windows: CSV rows, program name first. macOS: one program path per line. Linux: one
    command line per line (a Wine program shows as its Windows path)."""
    if sys.platform == "win32":
        command = ["tasklist", "/FO", "CSV", "/NH"]
        flags = subprocess.CREATE_NO_WINDOW
    elif sys.platform == "darwin":
        command, flags = ["ps", "-A", "-o", "comm="], 0
    else:
        command, flags = ["ps", "-A", "-o", "args="], 0
    return subprocess.run(
        command, capture_output=True, text=True, errors="replace", check=True, creationflags=flags
    ).stdout


def _is_live_program_name(name: str) -> bool:
    return name.strip().lower().startswith(_LIVE_PROGRAM_NAME_PREFIX)


def _is_live_under_wine(command_line: str) -> bool:
    """'C:\\Program Files\\Ableton\\Live 12 Suite\\Program\\Ableton Live 12 Suite.exe' → True."""
    end_of_program = command_line.lower().find(".exe")
    if end_of_program < 0:
        return False
    program_name = command_line[:end_of_program].replace("\\", "/").rsplit("/", 1)[-1]
    return _is_live_program_name(program_name)
