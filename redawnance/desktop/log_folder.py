"""The folder with the log files, opened in Explorer, Finder or the Linux file manager."""

from pathlib import Path

from redawnance.desktop.default_app import open_with_default_app


class FileManagerLogFolder:
    """Implements api.ports.LogFolder."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder

    @property
    def folder(self) -> Path:
        return self._folder

    def open(self) -> None:
        self._folder.mkdir(parents=True, exist_ok=True)
        open_with_default_app(self._folder)
