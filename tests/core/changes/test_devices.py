from ableton_vcs.core.changes.devices import describe_device_changes
from ableton_vcs.core.models.project_summary import DeviceSummary
from tests.builders.summaries import make_track


def device_lines(old: tuple[DeviceSummary, ...], new: tuple[DeviceSummary, ...]) -> list[str]:
    return describe_device_changes(
        make_track(name="Bass", devices=old), make_track(name="Bass", devices=new), "'Bass'"
    )


def test_reports_added_and_removed_devices_respecting_duplicates() -> None:
    eq, reverb = DeviceSummary("EQ Eight"), DeviceSummary("Reverb")
    assert device_lines((eq, reverb), (eq, eq)) == [
        "'Bass': added EQ Eight",
        "'Bass': removed Reverb",
    ]


def test_reports_changed_settings_for_plugins_and_built_in_devices() -> None:
    old = (DeviceSummary("Serum", "aaa"), DeviceSummary("EQ Eight", "ccc"))
    new = (DeviceSummary("Serum", "bbb"), DeviceSummary("EQ Eight", "ddd"))
    assert device_lines(old, new) == [
        "'Bass': Serum settings changed",
        "'Bass': EQ Eight settings changed",
    ]


def test_same_named_devices_are_compared_in_order() -> None:
    eq_flat, eq_boosted = DeviceSummary("EQ Eight", "flat"), DeviceSummary("EQ Eight", "boost")
    assert device_lines((eq_flat, eq_flat), (eq_flat, eq_boosted)) == [
        "'Bass': EQ Eight settings changed"
    ]


def test_reports_device_turned_off_pairing_duplicates_in_order() -> None:
    eq_on, eq_off = DeviceSummary("EQ Eight"), DeviceSummary("EQ Eight", is_on=False)
    assert device_lines((eq_on, eq_on), (eq_on, eq_off)) == ["'Bass': EQ Eight turned off"]
