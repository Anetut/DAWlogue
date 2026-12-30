"""Read one value of a JSON record as the type the app relies on, or raise ValueError.

JSON from disk can hold anything where a text or a number belongs. A wrong type caught here
makes the record count as damaged; let through, it would fail much later, far from the cause
(a date without a time zone, say, when versions are sorted).
"""

from collections.abc import Mapping
from datetime import datetime


def text(value: object) -> str:
    if not isinstance(value, str):
        raise ValueError(f"not a text: {value!r}")
    return value


def optional_text(value: object) -> str | None:
    return None if value is None else text(value)


def text_list(values: object) -> tuple[str, ...]:
    if not isinstance(values, list):
        raise ValueError(f"not a list of texts: {values!r}")
    return tuple(text(value) for value in values)


def size(value: object) -> int:
    """A number of bytes: a whole number, not negative (and not a JSON true/false)."""
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError(f"not a size: {value!r}")
    return value


def moment(value: object) -> datetime:
    """An ISO 8601 time with its time zone, as the app writes them."""
    parsed = datetime.fromisoformat(text(value))
    if parsed.tzinfo is None:
        raise ValueError(f"a time without a time zone: {value!r}")
    return parsed


def text_map(value: object) -> dict[str, str]:
    if not isinstance(value, Mapping):
        raise ValueError(f"not an object: {value!r}")
    return {text(key): text(item) for key, item in value.items()}
