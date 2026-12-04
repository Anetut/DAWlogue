"""Native Windows dialogs, opened through the pywebview window."""

from pathlib import Path

import webview


class PywebviewDialogs:
    """Implements api.frontend_api.NativeDialogs. `attach_window` must be called before use."""

    def __init__(self) -> None:
        self._window: webview.Window | None = None

    def attach_window(self, window: webview.Window) -> None:
        self._window = window

    def choose_folder(self) -> Path | None:
        if self._window is None:
            raise RuntimeError("Dialogs used before the window was created.")
        selection = self._window.create_file_dialog(webview.FileDialog.FOLDER)
        return Path(selection[0]) if selection else None
