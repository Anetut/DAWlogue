import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.parts.devices import summarize_devices
from ableton_vcs.core.models.project_summary import DeviceSummary
from tests.builders.als_files import make_native_device_xml, make_plugin_device_xml, make_track_xml


def summarize_track_devices(devices_xml: str) -> list[DeviceSummary]:
    track_xml = make_track_xml("AudioTrack", 1, "Vox", devices_xml=devices_xml)
    return summarize_devices(ElementTree.fromstring(track_xml))


def test_built_in_devices_get_the_names_live_shows() -> None:
    unnamed_eq_xml = '<Eq8 Id="1"><UserName Value="" /></Eq8>'
    renamed_reverb_xml = '<Reverb Id="2"><UserName Value="Ambience" /></Reverb>'
    devices = summarize_track_devices(unnamed_eq_xml + renamed_reverb_xml)
    assert [device.name for device in devices] == ["EQ Eight", "Ambience"]
    assert not devices[0].is_plugin


def plugin_fingerprint(state_buffer: str, preset_id: int = 2) -> str | None:
    [device] = summarize_track_devices(make_plugin_device_xml("Serum", state_buffer, preset_id))
    assert device.name == "Serum"
    return device.plugin_state_fingerprint


def test_plugin_fingerprint_changes_only_with_plugin_state() -> None:
    assert plugin_fingerprint("AAAA") == plugin_fingerprint("AAAA")
    assert plugin_fingerprint("AAAA") != plugin_fingerprint("BBBB")


def test_plugin_fingerprint_ignores_ids_live_renumbers_on_every_save() -> None:
    # Seen in a real Live 10 set: only <VstPreset Id="5"> → Id="6" differed between two saves.
    assert plugin_fingerprint("AAAA", preset_id=5) == plugin_fingerprint("AAAA", preset_id=6)


def test_reads_device_power_buttons() -> None:
    devices_xml = make_native_device_xml("Eq8") + make_native_device_xml("Reverb", is_on=False)
    assert [(device.name, device.is_on) for device in summarize_track_devices(devices_xml)] == [
        ("EQ Eight", True),
        ("Reverb", False),
    ]


def test_missing_power_button_means_on() -> None:
    [device] = summarize_track_devices('<Reverb Id="2" />')
    assert device.is_on
