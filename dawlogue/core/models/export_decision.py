"""What to do with a mix the user just exported into the project folder."""

from enum import Enum


class ExportDecision(Enum):
    ATTACH = "attach"  # it sounds like the version the project is on: attach it there
    ASK_UNSAVED = "ask_unsaved"  # the DAW had unsaved changes: it matches nothing stored
    ASK_UNKNOWN = "ask_unknown"  # the DAW's state can't be seen, or another set is open in it
    ASK_REPLACE = "ask_replace"  # the version has a preview already: replace it?
    IGNORE = "ignore"  # nothing to attach it to (no version yet)
