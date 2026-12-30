"""The DAW programs as seen from the system: is one running, and open a set in it."""

import subprocess
import sys
from pathlib import Path

from redawnance.core.daw import DawFormat
from redawnance.desktop.default_app import open_with_default_app


class SystemDawPrograms:
    """Implements api.ports.DawPrograms. Each DAW recognises itself in the process list
    (core.daw.DawFormat.is_running_in); this class only lists the processes."""

    def is_running(self, daw: DawFormat) -> bool:
        try:
            process_list = _list_processes()
        except (OSError, subprocess.CalledProcessError):
            return False  # unknown: the app then just skips the advice about the DAW
        return daw.is_running_in(process_list, sys.platform)

    def open_set(self, set_path: Path) -> None:
        """The system opens the set with the program it uses for that file type."""
        open_with_default_app(set_path)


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
