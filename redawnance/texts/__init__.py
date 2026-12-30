"""Every text the app shows that Python writes: messages, names, notes. The wording lives here only.

To change what the app says, edit the class for that area (`project_texts.py`, `restore_texts.py`
and so on): a fixed text is an attribute, a text with values in it is a small method whose
arguments name those values. Code asks for texts through `texts()`, never writes them itself.

A translation would subclass each area class, override what it translates (mypy checks that the
methods keep their arguments), and `texts()` would return those for the chosen language. Texts the
window shows by itself live in the frontend (frontend/src/app/shared/texts/), built the same way.
"""

from redawnance.texts.catalog import Texts

_ENGLISH = Texts()


def texts() -> Texts:
    """The texts in the app's language (English, the only one so far)."""
    return _ENGLISH
