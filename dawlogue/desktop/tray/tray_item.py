"""What a tray offers: menu items, and the calls every system's tray answers."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class TrayItem:
    label: str
    action: Callable[[], None]  # called on a thread of its own, never the tray's


class Tray(Protocol):
    def start(self) -> bool:
        """Show the icon. True once it shows; False when it can't, or can't tell yet (macOS
        adds it when the app's main loop runs: see is_showing)."""
        ...

    @property
    def is_showing(self) -> bool: ...

    def notify(self, title: str, message: str) -> bool:
        """A short notification from the icon; False where the system has none for trays."""
        ...

    def stop(self) -> None:
        """Remove the icon. Safe to call twice, or when it never showed."""
        ...
