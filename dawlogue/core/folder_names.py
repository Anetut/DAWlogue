"""How a project folder is named in the window and in messages."""

from pathlib import PurePath


def display_name(folder: PurePath) -> str:
    """Its name; a drive or a root, which has none ("X:\\", "/"), by its path."""
    return folder.name or str(folder)
