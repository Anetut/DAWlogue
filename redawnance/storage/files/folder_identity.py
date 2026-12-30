"""Which folder a path names: the identity the file system gives it (NTFS's file index, the inode
on macOS and Linux), which stays the same when the folder is moved or renamed and differs for
another folder put at the same path."""

from pathlib import Path

FolderIdentity = tuple[int, int]  # (device, file number)


def folder_identity(folder: Path) -> FolderIdentity | None:
    """None where the file system gives no file number (some network drives, FAT), or the folder
    can't be looked at: then only whether it is there can be told."""
    try:
        status = folder.stat()
    except OSError:
        return None
    return (status.st_dev, status.st_ino) if status.st_ino else None
