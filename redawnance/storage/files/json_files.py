"""Read and write the JSON files of the history (always written atomically)."""

import json
from pathlib import Path
from typing import Any

from redawnance.errors import HistoryStoreError
from redawnance.storage.files.atomic_write import write_bytes_atomically
from redawnance.texts import texts


def write_json_atomically(target: Path, data: Any) -> None:
    content = json.dumps(data, indent=2, ensure_ascii=False)
    write_bytes_atomically(target, content.encode("utf-8"))


def read_json_file(source: Path) -> Any:
    """Parse a JSON file; an unreadable or invalid file becomes a HistoryStoreError."""
    try:
        return json.loads(source.read_text(encoding="utf-8"))
    # ValueError: not JSON, or not UTF-8 text; RecursionError: nested deeper than Python goes.
    except (OSError, ValueError, RecursionError) as error:
        raise HistoryStoreError(texts().files.file_unreadable(source.name, error)) from error
