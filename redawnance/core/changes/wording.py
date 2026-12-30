"""Small helpers that turn numbers into the words used in change summaries, and group titles."""

import math
from collections import Counter
from collections.abc import Hashable, Iterable

from redawnance.core.models.project_summary import TrackKind

SONG_GROUP_TITLE = "Song"
TRACKS_GROUP_TITLE = "Tracks"
FILES_GROUP_TITLE = "Samples and files"

# Live's faders bottom out at -70 dB and show that as "-inf".
_SILENT_GAIN = 0.000316228
_PAN_DISPLAY_RANGE = 50  # Live shows pan as 50L … C … 50R


def count(amount: int, noun: str) -> str:
    return f"{amount} {noun}{'' if amount == 1 else 's'}"


def track_kind_name(kind: TrackKind) -> str:
    """How a track type is written: "audio", "MIDI", "group", "return", "main"."""
    return "MIDI" if kind is TrackKind.MIDI else kind.value


def format_decibels(linear_gain: float) -> str:
    """1.0 → "0.0", 0.5 → "-6.0", silence → "-inf"."""
    if linear_gain <= _SILENT_GAIN:
        return "-inf"
    return f"{20 * math.log10(linear_gain):.1f}"


def format_pan(pan: float) -> str:
    """-0.5 → "25L", 0 → "C", 1.0 → "50R"."""
    position = round(pan * _PAN_DISPLAY_RANGE)
    if position == 0:
        return "C"
    return f"{abs(position)}{'L' if position < 0 else 'R'}"


def format_bar(time_beats: float, time_signature: str | None) -> str:
    """Beat 48 in 4/4 → "bar 13"; Live counts bars from 1."""
    beats_per_bar = _beats_per_bar(time_signature)
    bar = time_beats / beats_per_bar + 1
    return f"bar {round(bar, 2):g}"


def count_differences[T: Hashable](old: Iterable[T], new: Iterable[T]) -> tuple[int, int]:
    """(only in old, only in new), respecting repeats: two equal notes vs one leaves one over."""
    old_counts, new_counts = Counter(old), Counter(new)
    return (old_counts - new_counts).total(), (new_counts - old_counts).total()


def names_missing_from(names: list[str], other_names: list[str]) -> list[str]:
    """Names in `names` that `other_names` lacks, respecting duplicates (two EQs vs one)."""
    remaining = list(other_names)
    missing = []
    for name in names:
        if name in remaining:
            remaining.remove(name)
        else:
            missing.append(name)
    return missing


def _beats_per_bar(time_signature: str | None) -> float:
    numerator, _, denominator = (time_signature or "4/4").partition("/")
    try:
        return int(numerator) * 4 / int(denominator)
    except (ValueError, ZeroDivisionError):
        return 4.0
