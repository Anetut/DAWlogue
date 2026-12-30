"""Words both sides show must read the same: Python names them in messages and folder names, the
window everywhere else. Each side keeps its own texts (see redawnance/texts/__init__.py)."""

from pathlib import Path

from redawnance.texts import texts

_FRONTEND_HISTORY_TEXTS = (
    Path(__file__).resolve().parent.parent
    / "frontend"
    / "src"
    / "app"
    / "shared"
    / "texts"
    / "en"
    / "history-texts.en.ts"
)


def test_the_starting_point_has_the_same_name_on_both_sides() -> None:
    frontend_texts = _FRONTEND_HISTORY_TEXTS.read_text(encoding="utf-8")
    assert f'startingPointName: "{texts().history.starting_point_name}"' in frontend_texts
