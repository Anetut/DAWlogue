"""What the API needs from the outside world. The desktop layer provides the real versions;
tests pass fakes.
"""

from pathlib import Path
from typing import Protocol

from redawnance.core.daw import DawFormat


class NativeDialogs(Protocol):
    def choose_folder(self, start_in: Path | None = None) -> Path | None: ...

    def choose_audio_file(self) -> Path | None: ...

    def choose_save_path(self, suggested_file_name: str) -> Path | None: ...

    def choose_image_files(self) -> list[Path]:
        """Screenshots for a problem report; empty when the user cancels."""
        ...


class DawPrograms(Protocol):
    """The DAW programs on this computer."""

    def is_running(self, daw: DawFormat) -> bool:
        """False when it can't be told: the app then just skips advice about the DAW."""
        ...

    def open_set(self, set_path: Path) -> None:
        """Like a double-click: starts the DAW, or makes the running one switch to this set."""
        ...


class LogFolder(Protocol):
    @property
    def folder(self) -> Path: ...

    def open(self) -> None:
        """Show the folder with the log files (in Explorer, Finder or the Linux file manager)."""
        ...


class PreviewServer(Protocol):
    def url_for(self, snapshot_id: str, version: str) -> str:
        """A link the <audio> player can stream from; `version` changes with each new preview."""
        ...


class SystemShell(Protocol):
    """The file manager and the browser: showing the project folder, and problem reports."""

    @property
    def file_manager_name(self) -> str:
        """What people call it on this system, as in "Show in Explorer": Explorer or Finder."""
        ...

    def open_folder(self, folder: Path) -> None:
        """Open the folder itself in the file manager, as a double-click would."""
        ...

    def move_to_trash(self, path: Path) -> None:
        """To the Recycle Bin or Trash, never deleted for good; RedawnanceError when it failed."""
        ...

    def show_file(self, path: Path) -> None:
        """Open the file's folder with the file selected (Explorer, Finder, file manager)."""
        ...

    def open_link(self, link: str) -> bool:
        """Open a web address in the browser, or a mailto link in the email program; False when
        nothing could open it."""
        ...


class BackgroundRunning(Protocol):
    """Keeping ReDAWnance running, in the tray, when its window is closed."""

    @property
    def is_available(self) -> bool:
        """False without a tray (Linux): closing always quits, and the option is not offered."""
        ...


class LoginStart(Protocol):
    """Starting ReDAWnance, minimized, when the user logs in to the computer."""

    @property
    def is_available(self) -> bool:
        """False on a system where ReDAWnance doesn't know how: the option is then not offered."""
        ...

    def is_enabled(self) -> bool: ...

    def set_enabled(self, enabled: bool) -> None:
        """RedawnanceError when the system refused the change."""


class UnsavedSetWatching(Protocol):
    """Reminding the user of unsaved changes in the DAW, or saving them for the user."""

    @property
    def is_available(self) -> bool:
        """False where ReDAWnance can't see the DAW's window: the option is then not offered."""
        ...

    def has_unsaved_set(self) -> bool:
        """Whether the DAW's window shows a set with unsaved changes right now (its title)."""
        ...
