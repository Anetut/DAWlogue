"""The system's own file and folder dialogs, opened through the pywebview window."""

from pathlib import Path

import webview

from redawnance.constants import PREVIEW_AUDIO_SUFFIXES, PROBLEM_REPORT_IMAGE_SUFFIXES
from redawnance.texts import texts


class PywebviewDialogs:
    """Implements api.ports.NativeDialogs. `attach_window` must be called before use."""

    def __init__(self) -> None:
        self._window: webview.Window | None = None

    def attach_window(self, window: webview.Window) -> None:
        self._window = window

    def choose_folder(self, start_in: Path | None = None) -> Path | None:
        """`start_in`: the folder the picker opens in, when given."""
        selection = self._window_for_dialogs().create_file_dialog(
            webview.FileDialog.FOLDER, directory=str(start_in) if start_in else ""
        )
        return Path(selection[0]) if selection else None

    def choose_audio_file(self) -> Path | None:
        patterns = ";".join(f"*{suffix}" for suffix in sorted(PREVIEW_AUDIO_SUFFIXES))
        selection = self._window_for_dialogs().create_file_dialog(
            webview.FileDialog.OPEN, file_types=(texts().previews.audio_files_filter(patterns),)
        )
        return Path(selection[0]) if selection else None

    def choose_image_files(self) -> list[Path]:
        patterns = ";".join(f"*{suffix}" for suffix in sorted(PROBLEM_REPORT_IMAGE_SUFFIXES))
        selection = self._window_for_dialogs().create_file_dialog(
            webview.FileDialog.OPEN,
            allow_multiple=True,
            file_types=(texts().previews.image_files_filter(patterns),),
        )
        return [Path(path) for path in selection or ()]

    def choose_save_path(self, suggested_file_name: str) -> Path | None:
        selection = self._window_for_dialogs().create_file_dialog(
            webview.FileDialog.SAVE, save_filename=suggested_file_name
        )
        return Path(selection[0]) if selection else None

    def _window_for_dialogs(self) -> webview.Window:
        if self._window is None:
            raise RuntimeError("Dialogs used before the window was created.")
        return self._window
