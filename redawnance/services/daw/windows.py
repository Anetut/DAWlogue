"""The DAW's main window among the desktop's windows, and what its title says."""

from collections.abc import Sequence

from redawnance.core.daw import DawFormat
from redawnance.core.models.daw_window import DawWindow
from redawnance.core.models.desktop_windows import DesktopWindows


def find_daw_window(
    windows: DesktopWindows, daws: Sequence[DawFormat]
) -> tuple[DawFormat, DawWindow] | None:
    """The first main window of a supported DAW (one DAW runs once)."""
    for title in windows.titles:
        for daw in daws:
            window = daw.read_window_title(title)
            if window is not None:
                return daw, window
    return None
