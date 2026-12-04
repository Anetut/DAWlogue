from ableton_vcs.core.changes.locators import describe_locator_changes
from ableton_vcs.core.models.project_summary import LocatorSummary
from tests.builders.summaries import make_project_summary


def locator_lines(
    old: tuple[LocatorSummary, ...], new: tuple[LocatorSummary, ...], time_signature: str = "4/4"
) -> list[str]:
    return describe_locator_changes(
        make_project_summary(locators=old, time_signature=time_signature),
        make_project_summary(locators=new, time_signature=time_signature),
    )


def test_reports_added_and_removed_locators() -> None:
    intro, drop = LocatorSummary("1", "Intro", 0), LocatorSummary("2", "Drop", 64)
    assert locator_lines((intro,), (drop,)) == [
        "Locator 'Drop' added at bar 17",
        "Locator 'Intro' removed",
    ]


def test_reports_renamed_and_moved_locators_by_id() -> None:
    old, new = LocatorSummary("2", "??", 32), LocatorSummary("2", "Drop", 48)
    assert locator_lines((old,), (new,)) == [
        "Locator '??' renamed to 'Drop'",
        "Locator 'Drop' moved from bar 9 to bar 13",
    ]


def test_bars_follow_the_time_signature() -> None:
    old, new = LocatorSummary("1", "Bridge", 0), LocatorSummary("1", "Bridge", 9)
    assert locator_lines((old,), (new,), time_signature="3/4") == [
        "Locator 'Bridge' moved from bar 1 to bar 4"
    ]
