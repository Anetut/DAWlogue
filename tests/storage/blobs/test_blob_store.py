import hashlib
from pathlib import Path

import pytest

from dawlogue.errors import HistoryStoreError
from dawlogue.storage.blobs.blob_store import BlobStore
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


def test_lists_stored_blobs_and_leftovers(tmp_path: Path, store: BlobStore) -> None:
    entry = store.store_file(write_file(tmp_path / "kick.wav", b"kick drum"))
    write_file(tmp_path / "objects" / "incoming" / "tmp123", b"half a copy")
    write_file(tmp_path / "objects" / "notes.txt", b"not a blob")
    assert [(blob.blob_hash, blob.size_bytes) for blob in store.list_blobs()] == [
        (entry.blob_hash, len(b"kick drum"))
    ]
    assert [leftover.size_bytes for leftover in store.list_leftovers()] == [len(b"half a copy")]


def test_removing_a_blob_also_removes_its_empty_folder(tmp_path: Path, store: BlobStore) -> None:
    entry = store.store_file(write_file(tmp_path / "kick.wav", b"kick drum"))
    [blob] = store.list_blobs()
    store.remove(blob)
    assert not store.has_blob(entry.blob_hash)
    assert not (tmp_path / "objects" / entry.blob_hash[:2]).exists()


@pytest.mark.parametrize(
    "blob_hash",
    [pytest.param("../../../secret.txt", id="a path"), pytest.param("abc", id="too short")],
)
def test_only_a_blob_hash_names_a_stored_file(store: BlobStore, blob_hash: str) -> None:
    with pytest.raises(HistoryStoreError):
        store.blob_path(blob_hash)
