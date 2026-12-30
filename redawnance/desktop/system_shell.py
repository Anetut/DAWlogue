"""Show files and folders in Explorer, Finder or the Linux file manager, move them to the trash,
and open links."""

import subprocess
import sys
import webbrowser
from pathlib import Path

from redawnance.desktop.default_app import open_with_default_app
from redawnance.desktop.trash import move_to_trash
from redawnance.errors import RedawnanceError
from redawnance.texts import texts


class DesktopShell:
    """Implements api.ports.SystemShell."""

    @property
    def file_manager_name(self) -> str:
        if sys.platform == "win32":
            name = "Explorer"
        elif sys.platform == "darwin":
            name = "Finder"
        else:
            name = "file manager"  # Linux: Files, Dolphin, Thunar… depending on the desktop
        return name

    def open_folder(self, folder: Path) -> None:
        open_with_default_app(folder)

    def move_to_trash(self, path: Path) -> None:
        move_to_trash(path)

    def show_file(self, path: Path) -> None:
        if sys.platform == "win32":
            # Explorer reports exit code 1 even when it worked, so its result is not checked.
            subprocess.Popen(explorer_select_command(path))
        elif sys.platform == "darwin":
            try:
                subprocess.run(["open", "-R", str(path)], capture_output=True, check=True)
            except (OSError, subprocess.CalledProcessError) as error:
                raise RedawnanceError(texts().files.cannot_show_in_finder(path.name)) from error
        else:
            # Linux file managers have no common way to select a file: open its folder.
            open_with_default_app(path.parent)

    def open_link(self, link: str) -> bool:
        # Web addresses go to the default browser, mailto links to the email program set up for
        # them. True only means the system took the link: on Windows a mailto link can start an
        # email program that never shows a window, which is why the browser is offered first.
        return webbrowser.open(link)


def explorer_select_command(path: Path) -> str:
    """Explorer's command line that opens the file's folder with the file selected. One string,
    with only the path quoted: given a list, Python quotes the whole `/select,...` argument once
    the path has a space ("take 1.wav"), and Explorer then opens Documents instead."""
    return f'explorer /select,"{path}"'
