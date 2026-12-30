import xml.etree.ElementTree as ElementTree

from redawnance.core.models.project_summary import LocatorSummary
from redawnance.daws.ableton.als.parts.locators import summarize_locators
from tests.builders.als_files import make_als_xml, make_locator_xml


def test_reads_locators_in_song_order() -> None:
    locators_xml = make_locator_xml(2, "Drop", 64) + make_locator_xml(0, "Intro", 0)
    live_set = ElementTree.fromstring(make_als_xml(locators_xml=locators_xml)).find("LiveSet")
    assert live_set is not None
    assert summarize_locators(live_set) == [
        LocatorSummary(locator_id="0", name="Intro", time_beats=0),
        LocatorSummary(locator_id="2", name="Drop", time_beats=64),
    ]


def test_set_without_locators_has_none() -> None:
    assert summarize_locators(ElementTree.Element("LiveSet")) == []
