"""Move a file or folder to the Recycle Bin (Windows), the Trash (macOS) or the Linux trash.

Never a plain delete: whatever DAWlogue throws away, the user can still get back.
"""

import subprocess
import sys
from pathlib import Path

from dawlogue.errors import DawlogueError

# Defined on Windows only: type checkers on other systems then skip the Windows API it uses.
if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes

    class _FileOperation(ctypes.Structure):  # SHFILEOPSTRUCTW
        _fields_ = (
            ("hwnd", wintypes.HWND),
            ("wFunc", wintypes.UINT),
            ("pFrom", wintypes.LPCWSTR),
            ("pTo", wintypes.LPCWSTR),
            ("fFlags", ctypes.c_uint16),
            ("fAnyOperationsAborted", wintypes.BOOL),
            ("hNameMappings", ctypes.c_void_p),
            ("lpszProgressTitle", wintypes.LPCWSTR),
        )

    _DELETE = 0x3
    _SILENT = 0x4
    _NO_CONFIRMATION = 0x10
    _ALLOW_UNDO = 0x40
    _NO_ERROR_UI = 0x400
    _WANT_NUKE_WARNING = 0x4000

    def _move_to_recycle_bin(path: Path) -> None:
        operation = _FileOperation(
            wFunc=_DELETE,
            pFrom=f"{path}\0",  # a list of paths, ended by an empty one
            # ALLOW_UNDO sends it to the Recycle Bin. A drive without one (some network or USB
            # drives) would delete for good, so WANT_NUKE_WARNING makes Windows ask the user first.
            fFlags=_SILENT | _NO_CONFIRMATION | _ALLOW_UNDO | _NO_ERROR_UI | _WANT_NUKE_WARNING,
        )
        result = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(operation))
        if operation.fAnyOperationsAborted:
            raise DawlogueError(f"Nothing was deleted: moving '{path.name}' was cancelled.")
        if result != 0:
            raise _cannot_move(path, "the Recycle Bin")


def move_to_trash(path: Path) -> None:
    """Raises DawlogueError when it could not be moved; then nothing was deleted."""
    if sys.platform == "win32":
        _move_to_recycle_bin(path)
    elif sys.platform == "darwin":
        _run_or_explain(["osascript", "-e", _finder_delete_script(path)], path, "the Trash")
    else:
        _run_or_explain(["gio", "trash", str(path)], path, "the trash")


def _finder_delete_script(path: Path) -> str:
    quoted = str(path).replace("\\", "\\\\").replace('"', '\\"')
    return f'tell application "Finder" to delete POSIX file "{quoted}"'


def _run_or_explain(command: list[str], path: Path, trash_name: str) -> None:
    try:
        subprocess.run(command, capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError) as error:
        raise _cannot_move(path, trash_name) from error


def _cannot_move(path: Path, trash_name: str) -> DawlogueError:
    return DawlogueError(
        f"Nothing was deleted: '{path.name}' could not be moved to {trash_name}. A file in it "
        "may be in use; close other programs that use the project and try again."
    )
