"""Read the arrangement's locators (markers): <Locators><Locators><Locator Id=…>."""

import xml.etree.ElementTree as ElementTree

from redawnance.core.models.project_summary import LocatorSummary
from redawnance.daws.ableton.als.xml_values import float_at, value_at


def summarize_locators(live_set: ElementTree.Element) -> list[LocatorSummary]:
    """The set's locators in song order."""
    locators = [
        LocatorSummary(
            locator_id=locator.get("Id", ""),
            name=value_at(locator, "Name") or "",
            time_beats=float_at(locator, "Time") or 0.0,
        )
        for locator in live_set.findall("Locators/Locators/Locator")
    ]
    return sorted(locators, key=lambda locator: locator.time_beats)
