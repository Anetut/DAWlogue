import pytest

from redawnance.core.models.daw_window import DawWindow
from redawnance.core.models.unsaved_set_sighting import UnsavedSetSighting
from redawnance.core.models.unsaved_set_watch import UnsavedSetNudge, UnsavedSetWatch
from redawnance.core.models.unsaved_set_wishes import UnsavedSetWishes
from redawnance.core.unsaved_set_rules import (
    PAUSE_BEFORE_SAVING_SECONDS,
    WAIT_FOR_PAUSE_SECONDS,
    decide_unsaved_set_nudge,
)

INTERVAL = 900.0  # 15 minutes
PAUSED = PAUSE_BEFORE_SAVING_SECONDS
UNSAVED = DawWindow("Song", has_unsaved_changes=True)
SAVED = DawWindow("Song", has_unsaved_changes=False)
REMIND = UnsavedSetWishes(reminds=True, saves=False, interval_seconds=INTERVAL)
SAVE = UnsavedSetWishes(reminds=False, saves=True, interval_seconds=INTERVAL)
BOTH = UnsavedSetWishes(reminds=True, saves=True, interval_seconds=INTERVAL)
NEITHER = UnsavedSetWishes(reminds=False, saves=False, interval_seconds=INTERVAL)


def sighting(
    window: DawWindow | None = UNSAVED,
    is_in_front: bool = True,
    idle_seconds: float = PAUSED,
    is_in_open_project: bool = True,
) -> UnsavedSetSighting:
    return UnsavedSetSighting(window, is_in_front, idle_seconds, is_in_open_project)


NOT_SAFE_TO_SAVE = [
    pytest.param(sighting(is_in_front=False), id="another window is active"),
    pytest.param(sighting(window=DawWindow(None, True)), id="a set never saved"),
    pytest.param(sighting(is_in_open_project=False), id="a set of another project"),
]


def run(
    looks: list[tuple[float, UnsavedSetSighting]], wishes: UnsavedSetWishes
) -> list[tuple[float, UnsavedSetNudge]]:
    """Each look in turn, as the background thread makes them: the nudges, with their time."""
    watch = UnsavedSetWatch()
    nudges = []
    for now, look in looks:
        nudge, watch = decide_unsaved_set_nudge(look, watch, wishes, now)
        if nudge is not None:
            nudges.append((now, nudge))
    return nudges


def test_a_reminder_comes_once_the_changes_stayed_unsaved_for_the_interval() -> None:
    looks = [(0.0, sighting()), (899.0, sighting()), (900.0, sighting()), (905.0, sighting())]
    assert run(looks, REMIND) == [(900.0, UnsavedSetNudge.REMIND)]


def test_reminders_repeat_once_per_interval_while_the_changes_stay_unsaved() -> None:
    """A reminder missed while away from the computer comes again."""
    looks = [(seconds, sighting()) for seconds in (0.0, 900.0, 1500.0, 1800.0, 2700.0)]
    assert [now for now, _ in run(looks, REMIND)] == [900.0, 1800.0, 2700.0]


def test_saving_in_the_daw_starts_the_count_again() -> None:
    looks = [
        (0.0, sighting()),
        (600.0, sighting(window=SAVED)),
        (650.0, sighting()),
        (1000.0, sighting()),  # 900 s after the first changes, but only 350 s after the save
        (1550.0, sighting()),
    ]
    assert run(looks, REMIND) == [(1550.0, UnsavedSetNudge.REMIND)]


@pytest.mark.parametrize(
    "look",
    [
        pytest.param(sighting(window=SAVED), id="all saved"),
        pytest.param(sighting(window=None), id="the DAW is not running"),
    ],
)
def test_nothing_happens_without_unsaved_changes(look: UnsavedSetSighting) -> None:
    assert run([(0.0, look), (5000.0, look)], BOTH) == []


def test_nothing_happens_when_the_user_wants_neither() -> None:
    assert run([(0.0, sighting()), (5000.0, sighting())], NEITHER) == []


@pytest.mark.parametrize("wishes", [SAVE, BOTH], ids=["saving only", "saving and reminders"])
def test_saving_happens_when_the_user_is_in_the_daw_and_pauses(wishes: UnsavedSetWishes) -> None:
    looks = [(0.0, sighting()), (900.0, sighting(idle_seconds=PAUSED))]
    assert run(looks, wishes) == [(900.0, UnsavedSetNudge.SAVE)]


def test_saving_waits_while_the_user_keeps_working_then_saves_at_the_pause() -> None:
    looks = [
        (0.0, sighting()),
        (900.0, sighting(idle_seconds=0.5)),
        (905.0, sighting(idle_seconds=1.0)),
        (910.0, sighting(idle_seconds=PAUSED)),
    ]
    assert run(looks, SAVE) == [(910.0, UnsavedSetNudge.SAVE)]


def test_with_reminders_too_a_save_that_finds_no_pause_becomes_a_reminder() -> None:
    late = 900.0 + WAIT_FOR_PAUSE_SECONDS
    looks = [(0.0, sighting()), (900.0, sighting(idle_seconds=0)), (late, sighting(idle_seconds=0))]
    assert run(looks, BOTH) == [(late, UnsavedSetNudge.REMIND)]


def test_saving_only_never_reminds_and_saves_at_the_first_pause_however_late() -> None:
    late = 900.0 + WAIT_FOR_PAUSE_SECONDS
    looks = [
        (0.0, sighting()),
        (late, sighting(idle_seconds=0)),
        (late + 600.0, sighting(idle_seconds=0)),
        (late + 605.0, sighting(idle_seconds=PAUSED)),
    ]
    assert run(looks, SAVE) == [(late + 605.0, UnsavedSetNudge.SAVE)]


@pytest.mark.parametrize("look", NOT_SAFE_TO_SAVE)
def test_with_reminders_too_a_save_that_is_not_safe_becomes_a_reminder(
    look: UnsavedSetSighting,
) -> None:
    assert run([(0.0, look), (900.0, look)], BOTH) == [(900.0, UnsavedSetNudge.REMIND)]


@pytest.mark.parametrize("look", NOT_SAFE_TO_SAVE)
def test_saving_only_stays_quiet_while_saving_is_not_safe(look: UnsavedSetSighting) -> None:
    assert run([(0.0, look), (900.0, look), (5000.0, look)], SAVE) == []


def test_saving_only_saves_as_soon_as_the_user_comes_back_to_the_daw() -> None:
    elsewhere = sighting(is_in_front=False)
    looks = [(0.0, elsewhere), (900.0, elsewhere), (2000.0, elsewhere), (2005.0, sighting())]
    assert run(looks, SAVE) == [(2005.0, UnsavedSetNudge.SAVE)]


def test_a_save_attempt_that_left_the_changes_unsaved_is_tried_again_an_interval_later() -> None:
    """Live refuses to save while it records: the `*` stays, and ReDAWnance tries again later."""
    looks = [(seconds, sighting()) for seconds in (0.0, 900.0, 905.0, 1799.0, 1800.0)]
    assert run(looks, SAVE) == [(900.0, UnsavedSetNudge.SAVE), (1800.0, UnsavedSetNudge.SAVE)]
