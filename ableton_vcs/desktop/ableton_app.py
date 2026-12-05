"""Ableton Live as seen from Windows: is it running, and open a set in it."""

import csv
import os
import subprocess
from pathlib import Path

# Live's executable is named after its edition: "Ableton Live 12 Suite.exe", "Ableton Live 10
# Standard.exe". Other Ableton programs ("Ableton Index.exe") do not count.
_LIVE_PROCESS_NAME_PREFIX = "ableton live"


class WindowsAbletonApp:
    """Implements api.frontend_api.AbletonApp."""

    def is_running(self) -> bool:
        try:
            process_list = subprocess.run(
                ["tasklist", "/FO", "CSV", "/NH"],
                capture_output=True,
                text=True,
                errors="replace",
                check=True,
                creationflags=subprocess.CREATE_NO_WINDOW,
            ).stdout
        except (OSError, subprocess.CalledProcessError):
            return False  # unknown: the app then just skips the "Live is open" advice
        return any(
            row and row[0].lower().startswith(_LIVE_PROCESS_NAME_PREFIX)
            for row in csv.reader(process_list.splitlines())
        )

    def open_set(self, set_path: Path) -> None:
        """Like a double-click: starts Live, or makes the running Live switch to this set."""
        os.startfile(set_path)
