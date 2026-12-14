"""Open a file or folder with the program the system uses for it, like a double-click."""

import os
import subprocess
import sys
from pathlib import Path

from dawlogue.errors import DawlogueError

# xdg-open hands the file to a program and exits; when it is still running after this long, the
# program it started is what keeps it busy, so it worked.
_XDG_OPEN_WAIT_SECONDS = 3


def open_with_default_app(path: Path) -> None:
    """A set opens in its DAW, a folder in Explorer, Finder or the Linux file manager."""
    if sys.platform == "win32":
        try:
            os.startfile(path)
        except OSError as error:
            raise _cannot_open(path) from error
    elif sys.platform == "darwin":
        _open_on_macos(path)
    else:
        _open_on_linux(path)


def _open_on_macos(path: Path) -> None:
    try:
        subprocess.run(["open", str(path)], capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError) as error:
        raise _cannot_open(path) from error


def _open_on_linux(path: Path) -> None:
    try:
        process = subprocess.Popen(
            ["xdg-open", str(path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,  # the program it starts outlives this app
        )
    except OSError as error:
        raise DawlogueError(
            "Opening files needs xdg-open, which is not installed (package xdg-utils)."
        ) from error
    try:
        exit_code = process.wait(timeout=_XDG_OPEN_WAIT_SECONDS)
    except subprocess.TimeoutExpired:
        return
    if exit_code != 0:
        raise _cannot_open(path)


def _cannot_open(path: Path) -> DawlogueError:
    if path.suffix:  # a file (a set): a folder always opens in the file manager
        return DawlogueError(
            f"Could not open '{path.name}': no program on this computer is set up to open "
            f"{path.suffix} files. Is the music program installed?"
        )
    return DawlogueError(f"Could not open '{path.name}'.")
