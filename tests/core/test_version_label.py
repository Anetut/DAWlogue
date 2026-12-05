import pytest

from ableton_vcs.core.version_label import suggest_next_version_label, validate_version_label
from ableton_vcs.errors import InvalidVersionLabelError


@pytest.mark.parametrize(
    ("parent_label", "existing_labels", "expected"),
    [
        pytest.param(None, [], "v1.0", id="first snapshot"),
        pytest.param("v1.3", ["v1.0", "v1.3"], "v1.4", id="increments the parent"),
        pytest.param("v1.2", ["v1.2", "v1.3"], "v1.2.1", id="first branch adds a level"),
        pytest.param("v1.2.1", ["v1.2", "v1.3", "v1.2.1"], "v1.2.2", id="continues a branch"),
        pytest.param(
            "v1.2", ["v1.2", "v1.3", "v1.2.1", "v1.2.2"], "v1.2a", id="later branches get a letter"
        ),
        pytest.param(
            "v1.2", ["v1.2", "v1.3", "v1.2.1", "v1.2a", "v1.2b"], "v1.2c", id="next free letter"
        ),
        pytest.param("v1.2a", ["v1.2a"], "v1.2a.1", id="a letter version continues with .1"),
        pytest.param("test", ["v1.0", "v2.5", "test"], "test.1", id="a name continues with .1"),
        pytest.param("test.1", ["test", "test.1"], "test.2", id="continues a named line"),
        pytest.param("test", ["test", "test.1"], "test-a", id="branch from a name"),
        pytest.param("Song v3", ["Song v3"], "Song v4", id="any trailing number counts up"),
        pytest.param(
            "V1.0", ["V1.0", "V1.1"], "V1.0.1", id="ignores case when checking taken labels"
        ),
    ],
)
def test_suggest_next_version_label(
    parent_label: str | None, existing_labels: list[str], expected: str
) -> None:
    assert suggest_next_version_label(parent_label, existing_labels) == expected


def test_validate_collapses_whitespace() -> None:
    assert validate_version_label("  v1.4   final ", []) == "v1.4 final"


@pytest.mark.parametrize(
    ("label", "existing_labels"),
    [
        pytest.param("   ", [], id="empty"),
        pytest.param("V1.0", ["v1.0"], id="duplicate regardless of case"),
        pytest.param("v" * 61, [], id="too long"),
    ],
)
def test_validate_rejects_invalid_labels(label: str, existing_labels: list[str]) -> None:
    with pytest.raises(InvalidVersionLabelError):
        validate_version_label(label, existing_labels)


def test_letters_continue_after_z() -> None:
    taken = [
        "v1.0",
        "v1.1",
        "v1.0.1",
        *(f"v1.0{letter}" for letter in "abcdefghijklmnopqrstuvwxyz"),
    ]
    assert suggest_next_version_label("v1.0", taken) == "v1.0aa"
