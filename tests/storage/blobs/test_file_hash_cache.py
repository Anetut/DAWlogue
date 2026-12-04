import json
import os
from pathlib import Path

from ableton_vcs.storage.blobs.file_hash_cache import FileHashCache, FileStatus
from tests.builders.files import write_file


def test_unchanged_file_is_served_from_cache(tmp_path: Path) -> None:
    cache_path = tmp_path / "cache.json"
    sample = write_file(tmp_path / "a.wav", b"one")
    cache = FileHashCache(cache_path)
    first = cache.hash_file("a.wav", sample, FileStatus.of(sample))
    cache.save()
    # Change the content but restore size and mtime: a cache hit must not re-read the file.
    status = sample.stat()
    sample.write_bytes(b"two")
    os.utime(sample, ns=(status.st_atime_ns, status.st_mtime_ns))
    assert FileHashCache(cache_path).hash_file("a.wav", sample, FileStatus.of(sample)) == first


def test_modified_file_is_rehashed(tmp_path: Path) -> None:
    sample = write_file(tmp_path / "a.wav", b"one")
    cache = FileHashCache(tmp_path / "cache.json")
    first = cache.hash_file("a.wav", sample, FileStatus.of(sample))
    sample.write_bytes(b"longer content")
    assert cache.hash_file("a.wav", sample, FileStatus.of(sample)) != first


def test_damaged_cache_file_is_ignored(tmp_path: Path) -> None:
    cache_path = write_file(tmp_path / "cache.json", "not json")
    sample = write_file(tmp_path / "a.wav", b"one")
    entry = FileHashCache(cache_path).hash_file("a.wav", sample, FileStatus.of(sample))
    assert entry.size_bytes == 3


def test_cache_file_uses_named_fields(tmp_path: Path) -> None:
    cache_path = tmp_path / "cache.json"
    sample = write_file(tmp_path / "a.wav", b"one")
    cache = FileHashCache(cache_path)
    entry = cache.hash_file("a.wav", sample, FileStatus.of(sample))
    cache.save()
    stored = json.loads(cache_path.read_text(encoding="utf-8"))["files"]["a.wav"]
    assert stored == {
        "size_bytes": 3,
        "modified_time_ns": sample.stat().st_mtime_ns,
        "hash": entry.blob_hash,
    }


def test_cache_in_an_older_format_is_rebuilt(tmp_path: Path) -> None:
    cache_path = write_file(tmp_path / "cache.json", '{"files": {"a.wav": [3, 1, "old-hash"]}}')
    sample = write_file(tmp_path / "a.wav", b"one")
    entry = FileHashCache(cache_path).hash_file("a.wav", sample, FileStatus.of(sample))
    assert entry.blob_hash != "old-hash"
