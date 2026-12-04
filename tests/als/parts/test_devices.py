import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.parts.devices import summarize_devices
from ableton_vcs.core.models.project_summary import DeviceSummary
from tests.builders.als_files import (
    make_native_device_xml,
    make_parameter_xml,
    make_plugin_device_xml,
    make_track_xml,
)

ROOM_SIZE_TARGET_ID = 300


def summarize_track_devices(
    devices_xml: str, automated_target_ids: frozenset[str] = frozenset()
) -> list[DeviceSummary]:
    track_xml = make_track_xml("AudioTrack", 1, "Vox", devices_xml=devices_xml)
    return summarize_devices(ElementTree.fromstring(track_xml), automated_target_ids)


def test_built_in_devices_get_the_names_live_shows() -> None:
    unnamed_eq_xml = '<Eq8 Id="1"><UserName Value="" /></Eq8>'
    renamed_reverb_xml = '<Reverb Id="2"><UserName Value="Ambience" /></Reverb>'
    devices = summarize_track_devices(unnamed_eq_xml + renamed_reverb_xml)
    assert [device.name for device in devices] == ["EQ Eight", "Ambience"]


def plugin_fingerprint(state_buffer: str, preset_id: int = 2) -> str | None:
    [device] = summarize_track_devices(make_plugin_device_xml("Serum", state_buffer, preset_id))
    assert device.name == "Serum"
    return device.settings_fingerprint


def test_plugin_fingerprint_changes_only_with_plugin_state() -> None:
    assert plugin_fingerprint("AAAA") == plugin_fingerprint("AAAA")
    assert plugin_fingerprint("AAAA") != plugin_fingerprint("BBBB")


def test_plugin_fingerprint_ignores_ids_live_renumbers_on_every_save() -> None:
    # Seen in a real Live 10 set: only <VstPreset Id="5"> → Id="6" differed between two saves.
    assert plugin_fingerprint("AAAA", preset_id=5) == plugin_fingerprint("AAAA", preset_id=6)


def reverb_fingerprint(
    room_size: float,
    is_on: bool = True,
    extra_xml: str = "",
    automated_target_ids: frozenset[str] = frozenset(),
) -> str | None:
    parameters_xml = make_parameter_xml("RoomSize", ROOM_SIZE_TARGET_ID, room_size) + extra_xml
    reverb_xml = make_native_device_xml("Reverb", is_on, parameters_xml)
    [device] = summarize_track_devices(reverb_xml, automated_target_ids)
    return device.settings_fingerprint


def test_built_in_fingerprint_changes_with_a_parameter_value() -> None:
    assert reverb_fingerprint(room_size=50) == reverb_fingerprint(room_size=50)
    assert reverb_fingerprint(room_size=50) != reverb_fingerprint(room_size=80)


def test_built_in_fingerprint_ignores_view_state_and_the_power_button() -> None:
    # Seen in real sets: which envelope is selected changes without the sound changing.
    view_state_xml = '<LastSelectedTimeableIndex Value="5" />'
    assert reverb_fingerprint(50) == reverb_fingerprint(50, extra_xml=view_state_xml)
    assert reverb_fingerprint(50, is_on=True) == reverb_fingerprint(50, is_on=False)


def test_built_in_fingerprint_ignores_automated_parameters() -> None:
    automated = frozenset({str(ROOM_SIZE_TARGET_ID)})
    assert reverb_fingerprint(50, automated_target_ids=automated) == reverb_fingerprint(
        80, automated_target_ids=automated
    )


def test_built_in_fingerprint_includes_devices_inside_racks() -> None:
    def rack_fingerprint(room_size: float) -> str | None:
        inner_reverb_xml = make_native_device_xml(
            "Reverb", parameters_xml=make_parameter_xml("RoomSize", 300, room_size)
        )
        rack_xml = make_native_device_xml(
            "AudioEffectGroupDevice",
            parameters_xml=f"<Branches><Devices>{inner_reverb_xml}</Devices></Branches>",
        )
        [rack] = summarize_track_devices(rack_xml)
        return rack.settings_fingerprint

    assert rack_fingerprint(50) != rack_fingerprint(80)


def test_reads_device_power_buttons() -> None:
    devices_xml = make_native_device_xml("Eq8") + make_native_device_xml("Reverb", is_on=False)
    assert [(device.name, device.is_on) for device in summarize_track_devices(devices_xml)] == [
        ("EQ Eight", True),
        ("Reverb", False),
    ]


def test_missing_power_button_means_on() -> None:
    [device] = summarize_track_devices('<Reverb Id="2" />')
    assert device.is_on
