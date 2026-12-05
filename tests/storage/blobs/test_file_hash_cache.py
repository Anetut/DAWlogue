import json
import os
import time
from pathlib import Path

from ableton_vcs.storage.blobs.file_hash_cache import FileHashCache, FileStatus
from tests.builders.files import write_file


def _saved_a_minute_ago(path: Path) -> Path:
    a_minute_ago_ns = time.time_ns() - 60_000_000_000
    os.utime(path, ns=(a_minute_ago_ns, a_minute_ago_ns))
    return path


def test_unchanged_file_is_served_from_cache(tmp_path: Path) -> None:
    cache_path = tmp_path / "cache.json"
    sample = _saved_a_minute_ago(write_file(tmp_path / "a.wav", b"one"))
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
    sample = _saved_a_minute_ago(write_file(tmp_path / "a.wav", b"one"))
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


def test_a_file_saved_moments_ago_is_read_again(tmp_path: Path) -> None:
    """Two saves in the same clock tick with the same size must not look like one."""
    sample = write_file(tmp_path / "a.wav", b"one")
    status = FileStatus.of(sample)
    cache = FileHashCache(tmp_path / "cache.json")
    first = cache.hash_file("a.wav", sample, status)
    sample.write_bytes(b"two")  # same size; pretend the clock did not move either
    os.utime(sample, ns=(status.modified_time_ns, status.modified_time_ns))
    assert cache.hash_file("a.wav", sample, FileStatus.of(sample)) != first


def test_a_file_is_trusted_once_its_save_is_two_seconds_old(tmp_path: Path) -> None:
    sample = write_file(tmp_path / "a.wav", b"one")
    status = FileStatus.of(sample)
    saved_ns = status.modified_time_ns
    cache = FileHashCache(tmp_path / "cache.json", now_ns=lambda: saved_ns + 1_000_000_000)
    cache.hash_file("a.wav", sample, status)
    assert cache.lookup("a.wav", status) is None  # 1 s after saving: not trusted yet
    later_cache = FileHashCache(tmp_path / "cache.json", now_ns=lambda: saved_ns + 3_000_000_000)
    entry = later_cache.hash_file("a.wav", sample, status)
    assert later_cache.lookup("a.wav", status) == entry
