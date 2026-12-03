import gzip
from pathlib import Path

import pytest

from ableton_vcs.als.als_reader import parse_als_bytes, read_als_file
from ableton_vcs.errors import InvalidAbletonSetError
from tests.builders.als_files import make_als_xml, write_als


def test_reads_gzipped_xml_file(tmp_path: Path) -> None:
    als_path = write_als(tmp_path / "Song.als", make_als_xml())
    assert read_als_file(als_path).tag == "Ableton"


@pytest.mark.parametrize(
    "content",
    [
        pytest.param(b"<Ableton />", id="not gzipped"),
        pytest.param(gzip.compress(b"<Ableton><LiveSet>"), id="broken xml"),
    ],
)
def test_rejects_unreadable_content(content: bytes) -> None:
    with pytest.raises(InvalidAbletonSetError):
        parse_als_bytes(content)
