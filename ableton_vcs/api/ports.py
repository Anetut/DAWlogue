"""What the API needs from the outside world. The desktop layer provides the real versions;
tests pass fakes.
"""

from pathlib import Path
from typing import Protocol


class NativeDialogs(Protocol):
    def choose_folder(self) -> Path | None: ...


class AbletonApp(Protocol):
    def is_running(self) -> bool: ...

    def open_set(self, set_path: Path) -> None: ...
