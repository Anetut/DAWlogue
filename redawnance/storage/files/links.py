"""Whether a path is a link: a symlink, or on Windows a junction (a folder link anyone can make)."""

from pathlib import Path


def is_link(path: Path) -> bool:
    """Not followed: True for a link even when what it points to is gone."""
    return path.is_symlink() or path.is_junction()
