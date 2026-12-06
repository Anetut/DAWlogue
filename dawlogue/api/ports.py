"""What the API needs from the outside world. The desktop layer provides the real versions;
tests pass fakes.
"""

from pathlib import Path
from typing import Protocol


class NativeDialogs(Protocol):
    def choose_folder(self) -> Path | None: ...

    def choose_audio_file(self) -> Path | None: ...

    def choose_save_path(self, suggested_file_name: str) -> Path | None: ...


class AbletonApp(Protocol):
    def is_running(self) -> bool: ...

    def open_set(self, set_path: Path) -> None: ...


class LogFolder(Protocol):
    def open(self) -> None:
        """Show the folder with the log files (in Explorer, Finder or the Linux file manager)."""
        ...


class PreviewServer(Protocol):
    def url_for(self, snapshot_id: str, version: str) -> str:
        """A link the <audio> player can stream from; `version` changes with each new preview."""
        ...
