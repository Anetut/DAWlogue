"""The folder with the log files, opened in Windows Explorer."""

import os
from pathlib import Path


class ExplorerLogFolder:
    """Implements api.ports.LogFolder."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder

    def open(self) -> None:
        self._folder.mkdir(parents=True, exist_ok=True)
        os.startfile(self._folder)
