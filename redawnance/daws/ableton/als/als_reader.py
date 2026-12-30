"""Open .als files: they are gzip-compressed XML documents."""

import gzip
import xml.etree.ElementTree as ElementTree
import zlib
from pathlib import Path

from redawnance.errors import InvalidSetError
from redawnance.texts import texts

_DAW_NAME = "Ableton Live"  # a product name: not translated


def read_als_file(als_path: Path) -> ElementTree.Element:
    """Parse an .als file on disk and return its root <Ableton> element."""
    try:
        return parse_als_bytes(als_path.read_bytes())
    except OSError as error:
        raise InvalidSetError(texts().files.set_unreadable(als_path.name, error)) from error


def parse_als_bytes(compressed_content: bytes) -> ElementTree.Element:
    """Decompress and parse .als content (e.g. read from the blob store)."""
    try:
        xml_content = gzip.decompress(compressed_content)
        return ElementTree.fromstring(xml_content)
    except (OSError, EOFError, zlib.error, ElementTree.ParseError) as error:
        raise InvalidSetError(texts().files.not_a_readable_set(_DAW_NAME, error)) from error
