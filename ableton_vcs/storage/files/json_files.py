"""Read and write the JSON files of the history (always written atomically)."""

import json
from pathlib import Path
from typing import Any

from ableton_vcs.errors import HistoryStoreError
from ableton_vcs.storage.files.atomic_write import write_bytes_atomically


def write_json_atomically(target: Path, data: Any) -> None:
    content = json.dumps(data, indent=2, ensure_ascii=False)
    write_bytes_atomically(target, content.encode("utf-8"))


def read_json_file(source: Path) -> Any:
    """Parse a JSON file; an unreadable or invalid file becomes a HistoryStoreError."""
    try:
        return json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise HistoryStoreError(f"Could not read '{source.name}': {error}") from error
