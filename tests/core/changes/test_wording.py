import pytest

from ableton_vcs.core.changes.wording import (
    count_differences,
    format_bar,
    format_decibels,
    format_pan,
)


@pytest.mark.parametrize(
    ("linear_gain", "expected"),
    [(1.0, "0.0"), (0.501187, "-6.0"), (1.995262, "6.0"), (0.0003162277571, "-inf"), (0.0, "-inf")],
)
def test_format_decibels(linear_gain: float, expected: str) -> None:
    assert format_decibels(linear_gain) == expected


@pytest.mark.parametrize(
    ("pan", "expected"), [(0.0, "C"), (-0.5, "25L"), (1.0, "50R"), (0.004, "C")]
)
def test_format_pan(pan: float, expected: str) -> None:
    assert format_pan(pan) == expected


@pytest.mark.parametrize(
    ("time_beats", "time_signature", "expected"),
    [
        (0, "4/4", "bar 1"),
        (48, "4/4", "bar 13"),
        (50, "4/4", "bar 13.5"),
        (9, "3/4", "bar 4"),
        (6, "6/8", "bar 3"),
        (8, None, "bar 3"),
    ],
)
def test_format_bar(time_beats: float, time_signature: str | None, expected: str) -> None:
    assert format_bar(time_beats, time_signature) == expected


def test_count_differences_respects_repeats() -> None:
    assert count_differences(["a", "a", "b"], ["a", "c", "c"]) == (2, 2)
