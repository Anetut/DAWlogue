import pytest

from redawnance.core.folder_name_rules import folder_name_problem


@pytest.mark.parametrize(
    "name", ["Night Drive Project v1.0", "Night Drive (alt mix)", "Beat #2 - final", "v1.0.1"]
)
def test_a_usual_name_is_fine(name: str) -> None:
    assert folder_name_problem(name) is None


@pytest.mark.parametrize(
    ("name", "problem"),
    [
        ("", "Give the copy a name."),
        ("   ", "Give the copy a name."),
        ("mix: final?", "can't have any of these"),
        ("drums/bass", "can't have any of these"),
        ("tab\tname", "can't have any of these"),
        ("Night Drive.", "can't end with a dot or a space"),
        ("Night Drive ", "can't end with a dot or a space"),
        ("CON", "for itself. Choose another one."),
        ("nul.txt", "for itself. Choose another one."),
        ("x" * 256, "at most 255 characters"),
    ],
)
def test_names_a_folder_cannot_have_say_why(name: str, problem: str) -> None:
    assert problem in (folder_name_problem(name) or "")


def test_a_name_that_only_starts_like_a_reserved_one_is_fine() -> None:
    assert folder_name_problem("Console mix") is None
