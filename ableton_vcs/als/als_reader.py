"""Open .als files: they are gzip-compressed XML documents."""

import gzip
import xml.etree.ElementTree as ElementTree
import zlib
from pathlib import Path

from ableton_vcs.errors import InvalidAbletonSetError


def read_als_file(als_path: Path) -> ElementTree.Element:
    """Parse an .als file on disk and return its root <Ableton> element."""
    try:
        return parse_als_bytes(als_path.read_bytes())
    except OSError as error:
        raise InvalidAbletonSetError(f"Could not read '{als_path.name}': {error}") from error


def parse_als_bytes(compressed_content: bytes) -> ElementTree.Element:
    """Decompress and parse .als content (e.g. read from the blob store)."""
    try:
        xml_content = gzip.decompress(compressed_content)
        return ElementTree.fromstring(xml_content)
    except (OSError, EOFError, zlib.error, ElementTree.ParseError) as error:
        raise InvalidAbletonSetError(f"This is not a readable Ableton Live Set: {error}") from error
