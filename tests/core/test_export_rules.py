import pytest

from redawnance.core.export_rules import decide_export
from redawnance.core.models.daw_window import DawWindow
from redawnance.core.models.export_decision import ExportDecision

SAVED = DawWindow("Song", has_unsaved_changes=False)
UNSAVED = DawWindow("Song", has_unsaved_changes=True)
SETS = {"Song", "Song alt"}


def decide(
    has_head: bool = True,
    head_has_preview: bool = False,
    can_see_daw: bool = True,
    daw_window: DawWindow | None = SAVED,
) -> ExportDecision:
    return decide_export(has_head, head_has_preview, can_see_daw, daw_window, SETS)


def test_a_saved_set_of_the_project_is_attached_by_itself() -> None:
    assert decide() is ExportDecision.ATTACH


def test_unsaved_changes_are_in_no_version_so_the_user_is_asked() -> None:
    assert decide(daw_window=UNSAVED) is ExportDecision.ASK_UNSAVED


@pytest.mark.parametrize(
    ("can_see_daw", "daw_window"),
    [
        pytest.param(False, None, id="the system shows no window titles"),
        pytest.param(True, None, id="the DAW shows no main window"),
        pytest.param(True, DawWindow("Other song", False), id="another project's set"),
        pytest.param(True, DawWindow(None, False), id="a set never saved"),
    ],
)
def test_when_the_set_can_not_be_told_the_user_is_asked(
    can_see_daw: bool, daw_window: DawWindow | None
) -> None:
    assert decide(can_see_daw=can_see_daw, daw_window=daw_window) is ExportDecision.ASK_UNKNOWN


def test_a_preview_already_there_is_not_replaced_without_asking() -> None:
    assert decide(head_has_preview=True) is ExportDecision.ASK_REPLACE


def test_without_a_version_there_is_nothing_to_attach_to() -> None:
    assert decide(has_head=False) is ExportDecision.IGNORE
