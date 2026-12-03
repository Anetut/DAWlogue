import pytest

from ableton_vcs.core.version_label import suggest_next_version_label, validate_version_label
from ableton_vcs.errors import InvalidVersionLabelError


@pytest.mark.parametrize(
    ("parent_label", "existing_labels", "expected"),
    [
        pytest.param(None, [], "v1.0", id="first snapshot"),
        pytest.param("v1.3", ["v1.0", "v1.3"], "v1.4", id="increments the parent"),
        pytest.param("v1.2", ["v1.2", "v1.3"], "v1.2.1", id="branching adds a level"),
        pytest.param(
            "v1.2", ["v1.2", "v1.3", "v1.2.1", "v1.2.2"], "v1.2.3", id="skips taken branch labels"
        ),
        pytest.param(
            "final mix", ["v1.0", "v2.5", "final mix"], "v2.6", id="unnumbered parent continues"
        ),
        pytest.param("demo", ["demo"], "v1.0", id="unnumbered history starts at v1.0"),
        pytest.param("V1.0", ["V1.0", "V1.1"], "v1.0.1", id="ignores case"),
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
