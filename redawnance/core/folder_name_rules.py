"""Which names a new folder can have, on every system a project may travel to: the strictest
rules (Windows') for all, so a copy made on a Mac still opens on a PC."""

import re

from redawnance.texts import texts

MAXIMUM_FOLDER_NAME_LENGTH = 255
FORBIDDEN_NAME_CHARACTERS = '\\ / : * ? " < > |'
_FORBIDDEN_CHARACTER = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
# Names Windows keeps for devices, with or without an extension ("CON", "nul.txt").
_RESERVED_NAME = re.compile(r"^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\..*)?$", re.IGNORECASE)


def folder_name_problem(name: str) -> str | None:
    """Why `name` can't be a folder's name, in words for the user; None when it can."""
    words = texts().restore
    if not name.strip():
        return words.copy_name_empty
    if _FORBIDDEN_CHARACTER.search(name):
        return words.copy_name_characters(FORBIDDEN_NAME_CHARACTERS)
    if name != name.rstrip(". "):
        return words.copy_name_ending
    if _RESERVED_NAME.match(name.strip()):
        return words.copy_name_reserved(name.strip())
    if len(name) > MAXIMUM_FOLDER_NAME_LENGTH:
        return words.copy_name_too_long(MAXIMUM_FOLDER_NAME_LENGTH)
    return None
