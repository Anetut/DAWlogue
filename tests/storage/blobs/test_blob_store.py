import hashlib
from pathlib import Path

import pytest

from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.storage.blobs.blob_store import BlobStore
from tests.builders.files import write_file


@pytest.fixture
def store(tmp_path: Path) -> BlobStore:
    return BlobStore(tmp_path / "objects")


def stored_file_count(tmp_path: Path) -> int:
    return sum(1 for path in (tmp_path / "objects").rglob("*") if path.is_file())


def test_stored_file_is_named_by_its_sha256(tmp_path: Path, store: BlobStore) -> None:
    entry = store.store_file(write_file(tmp_path / "kick.wav", b"kick drum"))
    assert entry.blob_hash == hashlib.sha256(b"kick drum").hexdigest()
    assert entry.size_bytes == len(b"kick drum")
    assert store.has_blob(entry.blob_hash)


def test_identical_files_are_stored_once(tmp_path: Path, store: BlobStore) -> None:
    first = store.store_file(write_file(tmp_path / "a.wav", b"same"))
    second = store.store_file(write_file(tmp_path / "b.wav", b"same"))
    assert first == second
    assert stored_file_count(tmp_path) == 1


def test_copy_blob_to_restores_content(tmp_path: Path, store: BlobStore) -> None:
    entry = store.store_file(write_file(tmp_path / "a.wav", b"content"))
    destination = tmp_path / "restored" / "a.wav"
    store.copy_blob_to(entry.blob_hash, destination)
    assert destination.read_bytes() == b"content"


def test_copy_blob_to_replaces_existing_file_without_leftovers(
    tmp_path: Path, store: BlobStore
) -> None:
    entry = store.store_file(write_file(tmp_path / "a.wav", b"old"))
    destination = write_file(tmp_path / "b.wav", b"new content")
    store.copy_blob_to(entry.blob_hash, destination)
    assert destination.read_bytes() == b"old"
    assert sorted(path.name for path in tmp_path.iterdir() if path.is_file()) == ["a.wav", "b.wav"]


def test_restoring_a_missing_blob_raises(tmp_path: Path, store: BlobStore) -> None:
    with pytest.raises(HistoryStoreError):
        store.copy_blob_to("0" * 64, tmp_path / "restored.wav")
