"""When to remind the user of unsaved changes in the DAW, and when ReDAWnance may save for them.

The DAW keeps unsaved changes only in memory, so ReDAWnance can't copy them; a crash loses them.
After the user's interval it reminds, saves with the DAW's own shortcut, or both, as the user
chose. A save goes only to the DAW's main window while it is the active one (never stealing focus,
never into a dialog), only for a set that has a file (else the DAW would ask where to save it) and
that belongs to the project open in ReDAWnance (whose history keeps every save, so an unwanted save
is just one more to go back from), and only after a few seconds without keyboard or mouse input,
so the keypress never mixes with typing or a drag. When that doesn't come together, a reminder if
the user wants reminders; otherwise the save simply waits for the next moment it can happen.
"""

from dataclasses import replace

from redawnance.core.models.unsaved_set_sighting import UnsavedSetSighting
from redawnance.core.models.unsaved_set_watch import UnsavedSetNudge, UnsavedSetWatch
from redawnance.core.models.unsaved_set_wishes import UnsavedSetWishes

PAUSE_BEFORE_SAVING_SECONDS = 3.0
# While the user keeps working in the DAW, a save waits this long for a pause; then a reminder.
WAIT_FOR_PAUSE_SECONDS = 60.0


def decide_unsaved_set_nudge(
    sighting: UnsavedSetSighting, watch: UnsavedSetWatch, wishes: UnsavedSetWishes, now: float
) -> tuple[UnsavedSetNudge | None, UnsavedSetWatch]:
    """What to do now, if anything, and what to remember for the next look. At most once per
    interval while the changes stay unsaved; saving (the `*` gone) starts over."""
    window = sighting.window
    if window is None or not window.has_unsaved_changes:
        return None, UnsavedSetWatch()
    watch = watch if watch.unsaved_since is not None else UnsavedSetWatch(unsaved_since=now)
    due_at = _next_nudge_at(watch, wishes.interval_seconds)
    if not (wishes.reminds or wishes.saves) or now < due_at:
        return None, watch
    nudge = _choose_nudge(sighting, wishes, waited_seconds=now - due_at)
    if nudge is None:
        return None, watch  # still due: the next look tries again
    return nudge, replace(watch, last_nudge_at=now)


def can_save_for_user(sighting: UnsavedSetSighting) -> bool:
    """Everything that must hold for the save shortcut, apart from the pause."""
    window = sighting.window
    return (
        window is not None
        and window.set_name is not None
        and sighting.is_in_front
        and sighting.is_in_open_project
    )


def _next_nudge_at(watch: UnsavedSetWatch, interval_seconds: float) -> float:
    start = watch.last_nudge_at if watch.last_nudge_at is not None else watch.unsaved_since
    assert start is not None  # set by the caller before
    return start + interval_seconds


def _choose_nudge(
    sighting: UnsavedSetSighting, wishes: UnsavedSetWishes, waited_seconds: float
) -> UnsavedSetNudge | None:
    """None: nothing yet; a save waits for its moment."""
    reminder = UnsavedSetNudge.REMIND if wishes.reminds else None
    if not wishes.saves or not can_save_for_user(sighting):
        return reminder
    if sighting.idle_seconds >= PAUSE_BEFORE_SAVING_SECONDS:
        return UnsavedSetNudge.SAVE
    return None if waited_seconds < WAIT_FOR_PAUSE_SECONDS else reminder
