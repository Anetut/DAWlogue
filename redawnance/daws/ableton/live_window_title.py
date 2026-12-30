"""Live's main window title: "Song - Ableton Live 12 Suite", with a `*` after the set's name while
it has unsaved changes ("Song* - ...") and "Untitled" for a set never saved. Checked on Live 12.4
for Windows; Live's dialogs have an empty title."""

import re

from redawnance.core.models.daw_window import DawWindow

# The program's part names the version and the edition: "Ableton Live 12 Standard", "... 11 Lite".
_TITLE = re.compile(r"^(?P<name>.+?)(?P<unsaved>\*)? - Ableton Live \d+(?: [^-]+)?$")
# Live names a set it has no file for "Untitled" (in English; another language misses this, so
# the rules also ask whether the set belongs to the open project before saving it).
_UNTITLED_SET_NAME = "Untitled"


def read_live_window_title(title: str) -> DawWindow | None:
    match = _TITLE.match(title)
    if match is None:
        return None
    name = match["name"]
    return DawWindow(
        set_name=None if name == _UNTITLED_SET_NAME else name,
        has_unsaved_changes=match["unsaved"] is not None,
    )
