"""Which version an export of the song belongs to.

The DAW renders what is in the set at that moment, so an export sounds like the version the project
folder is on (the head; every save is kept, so normally the last save) as long as the DAW has no
unsaved changes: then it is attached there by itself. When that can't be told, or the set holds
changes that are in no version, or the version has a preview already, the user is asked instead.
"""

from collections.abc import Set

from redawnance.core.models.daw_window import DawWindow
from redawnance.core.models.export_decision import ExportDecision


def decide_export(
    has_head: bool,
    head_has_preview: bool,
    can_see_daw: bool,
    daw_window: DawWindow | None,
    project_set_names: Set[str],
) -> ExportDecision:
    """`can_see_daw`: this system lets ReDAWnance read the DAW's window title (Windows today).
    `daw_window`: what it says, None when the DAW shows no main window. `project_set_names`: the
    open project's sets, without their extension."""
    if not has_head:
        return ExportDecision.IGNORE
    if not can_see_daw or daw_window is None or daw_window.set_name not in project_set_names:
        return ExportDecision.ASK_UNKNOWN
    if daw_window.has_unsaved_changes:
        return ExportDecision.ASK_UNSAVED
    if head_has_preview:
        return ExportDecision.ASK_REPLACE
    return ExportDecision.ATTACH
