import hashlib
import io
import re
from pathlib import Path

import pytest

from redawnance.errors import FileInUseError
from redawnance.storage.blobs.file_hashing import READ_CHUNK_SIZE_BYTES, hash_file
from tests.builders.files import write_file

# Bigger than one read chunk, so the chunked loop is really exercised.
MULTI_CHUNK_CONTENT = bytes(range(256)) * (READ_CHUNK_SIZE_BYTES // 256 * 2 + 7)


def test_fingerprint_is_the_sha256_of_the_content(tmp_path: Path) -> None:
    entry = hash_file(write_file(tmp_path / "take.wav", MULTI_CHUNK_CONTENT))
    assert entry.blob_hash == hashlib.sha256(MULTI_CHUNK_CONTENT).hexdigest()
    assert entry.size_bytes == len(MULTI_CHUNK_CONTENT)


def test_copy_to_receives_exactly_the_hashed_bytes(tmp_path: Path) -> None:
    copy = io.BytesIO()
    hash_file(write_file(tmp_path / "take.wav", MULTI_CHUNK_CONTENT), copy_to=copy)
    assert copy.getvalue() == MULTI_CHUNK_CONTENT


def test_a_file_another_program_holds_open_is_named_in_a_clear_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    sample = tmp_path / "Recorded" / "take.wav"
    sample.parent.mkdir()
    sample.write_bytes(b"audio")

    def refuse(*args: object, **kwargs: object) -> None:
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(Path, "open", refuse)
    with pytest.raises(FileInUseError, match=re.escape("'Recorded/take.wav' can't be read")):
        hash_file(sample)
