"""Hide a folder in Windows Explorer (names starting with a dot are not hidden on Windows)."""

import sys
from pathlib import Path

_FILE_ATTRIBUTE_HIDDEN = 0x2


def mark_folder_hidden(folder: Path) -> None:
    if sys.platform != "win32":
        return
    import ctypes

    current_attributes = ctypes.windll.kernel32.GetFileAttributesW(str(folder))
    ctypes.windll.kernel32.SetFileAttributesW(
        str(folder), current_attributes | _FILE_ATTRIBUTE_HIDDEN
    )
