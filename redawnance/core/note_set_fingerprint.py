"""One short fingerprint for a whole set of notes, which can be added up across clips.

Each note gets a 64-bit hash and a set's fingerprint is their sum, so the fingerprint of two clips
together is the sum of theirs. That is what tells a consolidated clip apart from a new one: its
notes add up to exactly the notes of the clips it replaced, without storing every note twice.
"""

import hashlib
from collections.abc import Iterable

_BITS = 64
_MODULUS = 2**_BITS
_HEX_DIGITS = _BITS // 4


def fingerprint_note_set(note_descriptions: Iterable[str]) -> str:
    """Order does not matter; a note that appears twice counts twice."""
    total = sum(_note_hash(description) for description in note_descriptions)
    return _to_hex(total)


def combine_note_set_fingerprints(fingerprints: Iterable[str]) -> str:
    """The fingerprint of all the sets' notes together."""
    return _to_hex(sum(int(fingerprint, 16) for fingerprint in fingerprints))


def _note_hash(description: str) -> int:
    digest = hashlib.sha256(description.encode("utf-8")).hexdigest()
    return int(digest[:_HEX_DIGITS], 16)


def _to_hex(total: int) -> str:
    return f"{total % _MODULUS:0{_HEX_DIGITS}x}"
