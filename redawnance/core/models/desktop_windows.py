"""The desktop as the system shows it, for one look at the DAW: window titles, which window is
active, and how long the user has not touched keyboard or mouse."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DesktopWindows:
    titles: tuple[str, ...]  # the visible top-level windows' titles, of every program
    front_title: str | None  # the active window's title; None when no window is active
    idle_seconds: float
    # The active window itself, as the system names it: a keypress for the user goes out only
    # while this very window is still the active one. None when no window is active.
    front_window: int | None = None
