"""Read Ableton's scalar XML values, which are stored as <Tag Value="..."/>."""

import xml.etree.ElementTree as ElementTree


def value_at(element: ElementTree.Element | None, path: str) -> str | None:
    """The Value attribute of the element at `path`, or None when anything is missing."""
    if element is None:
        return None
    found = element.find(path)
    return found.get("Value") if found is not None else None


def is_switched_on(element: ElementTree.Element, switch_path: str) -> bool:
    """On/off switches are <Manual Value="true|false"/>; a missing switch means "on"."""
    return value_at(element, switch_path) != "false"
