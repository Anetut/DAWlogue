"""Entry point to a project's hidden history folder and everything stored in it."""

from pathlib import Path

from redawnance.constants import (
    BLOBS_FOLDER_NAME,
    HASH_CACHE_FILE_NAME,
    HISTORY_STORE_FOLDER_NAME,
    INCOMING_FOLDER_NAME,
    REPOSITORY_STATE_FILE_NAME,
    SNAPSHOTS_FOLDER_NAME,
)
from redawnance.errors import HistoryStoreError
from redawnance.storage.blobs.blob_store import BlobStore
from redawnance.storage.blobs.file_hash_cache import FileHashCache
from redawnance.storage.files.hidden_folder import mark_folder_hidden
from redawnance.storage.files.links import is_link
from redawnance.storage.records.repository_state_file import RepositoryStateFile
from redawnance.storage.records.snapshot_records import SnapshotRecords
from redawnance.texts import texts

# The folders the app writes in and deletes from. Through a link they would be somewhere else:
# Clean up deletes every file in objects/incoming/, so a linked one would empty another folder.
_FOLDERS_THAT_MUST_BE_REAL = (
    (),
    (BLOBS_FOLDER_NAME,),
    (BLOBS_FOLDER_NAME, INCOMING_FOLDER_NAME),
    (SNAPSHOTS_FOLDER_NAME,),
)


class HistoryStore:
    """`<project>/.redawnance/` with its blobs, snapshot records, state and hash cache."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.blobs = BlobStore(root / BLOBS_FOLDER_NAME)
        self.snapshot_records = SnapshotRecords(root / SNAPSHOTS_FOLDER_NAME)
        self.state_file = RepositoryStateFile(root / REPOSITORY_STATE_FILE_NAME)
        self.hash_cache = FileHashCache(root / HASH_CACHE_FILE_NAME)

    @classmethod
    def open_or_create(cls, project_folder: Path) -> "HistoryStore":
        """Raises HistoryStoreError, before reading or writing anything, when the history
        folder or one of its own folders is a link to another place."""
        root = project_folder / HISTORY_STORE_FOLDER_NAME
        _refuse_linked_folders(root)
        is_new = not root.exists()
        root.mkdir(exist_ok=True)
        if is_new:
            mark_folder_hidden(root)
        return cls(root)


def _refuse_linked_folders(root: Path) -> None:
    for parts in _FOLDERS_THAT_MUST_BE_REAL:
        folder = root.joinpath(*parts)
        if is_link(folder):
            name = "/".join((root.name, *parts))
            raise HistoryStoreError(texts().history_format.history_folder_is_a_link(name))
