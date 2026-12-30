"""Short fingerprints of XML content, to tell *that* something changed without storing it all."""

import hashlib
import xml.etree.ElementTree as ElementTree
from collections.abc import Iterable

_FINGERPRINT_LENGTH = 16


def fingerprint(parts: Iterable[str], length: int = _FINGERPRINT_LENGTH) -> str:
    """Hex digest of the parts; shorter lengths save space where thousands are stored (notes)."""
    digest = hashlib.sha256()
    for part in parts:
        digest.update(part.encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()[:length]


def describe_without_ids(element: ElementTree.Element) -> str:
    """Tag, attributes and text of one element, leaving out its Id.

    Live renumbers internal object ids on every save; they say nothing about the content, and
    including them would report a change after every Ctrl+S.
    """
    attributes = sorted((name, value) for name, value in element.attrib.items() if name != "Id")
    return f"<{element.tag} {attributes} {(element.text or '').strip()}>"
