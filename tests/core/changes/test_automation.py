from ableton_vcs.core.changes.automation import describe_automation_changes
from ableton_vcs.core.models.project_summary import AutomationSummary
from tests.builders.summaries import make_track


def test_reports_added_removed_and_changed_automation() -> None:
    old_lanes = (
        AutomationSummary("Volume", "aaa"),
        AutomationSummary("Pan", "bbb"),
        AutomationSummary("Reverb: Room Size", "ccc"),
    )
    new_lanes = (
        AutomationSummary("Volume", "aaa"),
        AutomationSummary("Reverb: Room Size", "ddd"),
        AutomationSummary("Send A", "eee"),
    )
    old = make_track(name="Lead", automations=old_lanes)
    new = make_track(name="Lead", automations=new_lanes)
    assert describe_automation_changes(old, new, "'Lead'") == [
        "'Lead': automation added: Send A",
        "'Lead': automation removed: Pan",
        "'Lead': automation changed: Reverb: Room Size",
    ]
