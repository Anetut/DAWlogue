"""Entry point to a project's hidden history folder and everything stored in it."""

from pathlib import Path

from ableton_vcs.constants import (
    BLOBS_FOLDER_NAME,
    HASH_CACHE_FILE_NAME,
    HISTORY_STORE_FOLDER_NAME,
    REPOSITORY_STATE_FILE_NAME,
    SNAPSHOTS_FOLDER_NAME,
)
from ableton_vcs.storage.blobs.blob_store import BlobStore
from ableton_vcs.storage.blobs.file_hash_cache import FileHashCache
from ableton_vcs.storage.files.hidden_folder import mark_folder_hidden
from ableton_vcs.storage.records.repository_state_file import RepositoryStateFile
from ableton_vcs.storage.records.snapshot_records import SnapshotRecords


class HistoryStore:
    """`<project>/.ableton-vcs/` with its blobs, snapshot records, state and hash cache."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.blobs = BlobStore(root / BLOBS_FOLDER_NAME)
        self.snapshot_records = SnapshotRecords(root / SNAPSHOTS_FOLDER_NAME)
        self.state_file = RepositoryStateFile(root / REPOSITORY_STATE_FILE_NAME)
        self.hash_cache = FileHashCache(root / HASH_CACHE_FILE_NAME)

    @classmethod
    def open_or_create(cls, project_folder: Path) -> "HistoryStore":
        root = project_folder / HISTORY_STORE_FOLDER_NAME
        is_new = not root.exists()
        root.mkdir(exist_ok=True)
        if is_new:
            mark_folder_hidden(root)
        return cls(root)
