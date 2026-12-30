"""Version labels like "v1.4": validation and suggesting the next one."""

import re
import string
from collections.abc import Collection, Iterator

from redawnance.errors import InvalidVersionLabelError
from redawnance.texts import texts

MAXIMUM_LABEL_LENGTH = 60
FIRST_VERSION_NUMBERS = (1, 0)
_NUMBERED_LABEL_PATTERN = re.compile(r"^v(\d+(?:\.\d+)*)$", re.IGNORECASE)
_TRAILING_NUMBER_PATTERN = re.compile(r"^(.*?)(\d+)$")


def suggest_next_version_label(parent_label: str | None, existing_labels: Collection[str]) -> str:
    """Suggest a free label following `parent_label`, the version the project is on.

    Continuing adds 1 to the last number: v1.3 → v1.4, test.1 → test.2. If that exists, this is a
    branch: the first one adds a level (v1.3.1, continued as v1.3.2), later ones get a letter
    (v1.3a, v1.3b). A label that does not end in a number continues with ".1": test → test.1,
    v1.3a → v1.3a.1.
    """
    if not parent_label or not parent_label.strip():
        return _suggest_after_highest_label({label.lower() for label in existing_labels})
    taken_labels = {label.lower() for label in existing_labels}
    return next(
        label for label in _labels_after(parent_label.strip()) if label.lower() not in taken_labels
    )


def _labels_after(parent_label: str) -> Iterator[str]:
    """Candidates in order of preference; endless, so a free one is always found."""
    trailing_number = _TRAILING_NUMBER_PATTERN.match(parent_label)
    if trailing_number:
        prefix, number = trailing_number.groups()
        yield f"{prefix}{int(number) + 1}"
    yield f"{parent_label}.1"
    separator = "" if trailing_number else "-"  # v1.3a, but test-a
    for letters in _letter_sequence():
        yield f"{parent_label}{separator}{letters}"


def _letter_sequence() -> Iterator[str]:
    """a … z, then aa, ab … like spreadsheet columns."""
    length = 1
    while True:
        yield from _letter_combinations(length)
        length += 1


def _letter_combinations(length: int) -> Iterator[str]:
    if length == 1:
        yield from string.ascii_lowercase
        return
    for first in string.ascii_lowercase:
        for rest in _letter_combinations(length - 1):
            yield first + rest


def validate_version_label(label: str, existing_labels: Collection[str]) -> str:
    """Return the cleaned-up label, or raise InvalidVersionLabelError explaining the problem."""
    cleaned_label = " ".join(label.split())
    if not cleaned_label:
        raise InvalidVersionLabelError(texts().history.version_name_missing)
    if len(cleaned_label) > MAXIMUM_LABEL_LENGTH:
        raise InvalidVersionLabelError(texts().history.version_name_too_long(MAXIMUM_LABEL_LENGTH))
    if cleaned_label.lower() in {existing.lower() for existing in existing_labels}:
        raise InvalidVersionLabelError(texts().history.version_name_taken(cleaned_label))
    return cleaned_label


def _suggest_after_highest_label(taken_labels: set[str]) -> str:
    numbered_labels = [
        numbers for label in taken_labels if (numbers := _parse_version_numbers(label)) is not None
    ]
    if not numbered_labels:
        return _first_free_label(FIRST_VERSION_NUMBERS, taken_labels)
    return _first_free_label(_increment_last_number(max(numbered_labels)), taken_labels)


def _first_free_label(numbers: tuple[int, ...], taken_labels: set[str]) -> str:
    while _format_label(numbers) in taken_labels:
        numbers = _increment_last_number(numbers)
    return _format_label(numbers)


def _parse_version_numbers(label: str) -> tuple[int, ...] | None:
    match = _NUMBERED_LABEL_PATTERN.match(label.strip())
    if match is None:
        return None
    return tuple(int(part) for part in match.group(1).split("."))


def _increment_last_number(numbers: tuple[int, ...]) -> tuple[int, ...]:
    return (*numbers[:-1], numbers[-1] + 1)


def _format_label(numbers: tuple[int, ...]) -> str:
    return "v" + ".".join(str(number) for number in numbers)
