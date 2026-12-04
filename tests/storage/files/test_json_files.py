from pathlib import Path

import pytest

from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.storage.files.json_files import read_json_file, write_json_atomically
from tests.builders.files import write_file


def test_json_survives_write_and_read(tmp_path: Path) -> None:
    data = {"label": "v1.0", "note": "première idée"}
    write_json_atomically(tmp_path / "record.json", data)
    assert read_json_file(tmp_path / "record.json") == data


@pytest.mark.parametrize(
    "content",
    [pytest.param(None, id="missing file"), pytest.param("not json", id="invalid json")],
)
def test_unreadable_json_raises(tmp_path: Path, content: str | None) -> None:
    if content is not None:
        write_file(tmp_path / "record.json", content)
    with pytest.raises(HistoryStoreError):
        read_json_file(tmp_path / "record.json")
