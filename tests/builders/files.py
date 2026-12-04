"""Write plain files (fake samples, exports, settings) into temporary test folders."""

from pathlib import Path


def write_file(path: Path, content: bytes | str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content.encode("utf-8") if isinstance(content, str) else content)
    return path
