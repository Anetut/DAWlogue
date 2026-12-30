import pytest

from redawnance.core.models.daw_window import DawWindow
from redawnance.daws.ableton.live_window_title import read_live_window_title


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        pytest.param("Song - Ableton Live 12 Standard", DawWindow("Song", False), id="saved"),
        pytest.param("Song* - Ableton Live 12 Suite", DawWindow("Song", True), id="unsaved"),
        pytest.param("Untitled - Ableton Live 12 Lite", DawWindow(None, False), id="new set"),
        pytest.param("Untitled* - Ableton Live 11 Intro", DawWindow(None, True), id="new, edited"),
        pytest.param(
            "Intro - Outro* - Ableton Live 12 Suite", DawWindow("Intro - Outro", True), id="dashes"
        ),
        pytest.param("Song* - Ableton Live 12 Suite Beta", DawWindow("Song", True), id="beta"),
    ],
)
def test_the_main_window_title_names_the_set_and_its_unsaved_changes(
    title: str, expected: DawWindow
) -> None:
    assert read_live_window_title(title) == expected


@pytest.mark.parametrize(
    "title",
    [
        pytest.param("", id="a dialog of Live"),
        pytest.param("Ableton Live 12 Suite", id="no set name"),
        pytest.param("Song* - Google Chrome", id="another program"),
        pytest.param("Ableton Live 12 Manual - Google Chrome", id="a web page about Live"),
    ],
)
def test_other_windows_are_not_the_main_window(title: str) -> None:
    assert read_live_window_title(title) is None
