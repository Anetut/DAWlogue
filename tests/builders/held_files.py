"""Make chosen files unreadable, as Ableton makes recordings it holds open on Windows."""

from pathlib import Path
from typing import Any

import pytest


class HeldFiles:
    """`hold(path)` makes opening the file fail like a file another program has open."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self._held: set[Path] = set()
        real_open = Path.open

        def open_unless_held(path: Path, *args: Any, **kwargs: Any) -> Any:
            if path in self._held:
                raise PermissionError(13, "Permission denied", str(path))
            return real_open(path, *args, **kwargs)

        monkeypatch.setattr(Path, "open", open_unless_held)

    def hold(self, path: Path) -> None:
        self._held.add(path)

    def release(self, path: Path) -> None:
        self._held.discard(path)
