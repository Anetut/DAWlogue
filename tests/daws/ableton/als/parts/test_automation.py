import xml.etree.ElementTree as ElementTree

import pytest

from redawnance.core.models.project_summary import AutomationSummary
from redawnance.daws.ableton.als.parts.automation import summarize_track_automation
from tests.builders.als_files import (
    BEFORE_SONG_START_TIME,
    make_automation_envelope_xml,
    make_native_device_xml,
    make_parameter_xml,
    make_plugin_device_xml,
    make_plugin_parameter_xml,
    make_send_parameters_xml,
    make_track_xml,
)

VOLUME_TARGET_ID = 100
RAMP = ((0.0, 0.5), (16.0, 1.0))


def summarize_lanes(envelopes_xml: str, devices_xml: str = "") -> list[AutomationSummary]:
    track_xml = make_track_xml(
        "AudioTrack",
        1,
        "Vox",
        devices_xml=devices_xml,
        mixer_xml=make_parameter_xml("Volume", VOLUME_TARGET_ID)
        + make_send_parameters_xml(first_target_id=200, send_count=2),
        envelopes_xml=envelopes_xml,
    )
    return summarize_track_automation(ElementTree.fromstring(track_xml))


def lane_names(envelopes_xml: str, devices_xml: str = "") -> list[str]:
    return [lane.parameter_name for lane in summarize_lanes(envelopes_xml, devices_xml)]


@pytest.mark.parametrize(
    ("target_id", "devices_xml", "expected_name"),
    [
        pytest.param(VOLUME_TARGET_ID, "", "Volume", id="mixer"),
        pytest.param(201, "", "Send B", id="second send"),
        pytest.param(
            300,
            make_native_device_xml("Reverb", parameters_xml=make_parameter_xml("RoomSize", 300)),
            "Reverb: Room Size",
            id="built-in device",
        ),
        pytest.param(
            400,
            make_plugin_device_xml(
                "Serum", "AAAA", parameters_xml=make_plugin_parameter_xml("Cutoff", 400)
            ),
            "Serum: Cutoff",
            id="plugin",
        ),
        pytest.param(999, "", "Unknown parameter", id="target not found"),
    ],
)
def test_names_the_automated_parameter(
    target_id: int, devices_xml: str, expected_name: str
) -> None:
    envelope_xml = make_automation_envelope_xml(target_id, RAMP)
    assert lane_names(envelope_xml, devices_xml) == [expected_name]


def test_lane_without_breakpoints_in_the_song_is_not_automation() -> None:
    # Live keeps such lanes for plain values, e.g. the main track's tempo.
    envelope_xml = make_automation_envelope_xml(VOLUME_TARGET_ID, breakpoints=())
    assert BEFORE_SONG_START_TIME in envelope_xml
    assert lane_names(envelope_xml) == []


def test_lanes_with_the_same_name_are_numbered() -> None:
    reverb_xml = make_native_device_xml(
        "Reverb", parameters_xml=make_parameter_xml("RoomSize", 300)
    )
    second_reverb_xml = reverb_xml.replace('Id="300"', 'Id="301"')
    first_lane_xml = make_automation_envelope_xml(300, RAMP)
    envelopes_xml = first_lane_xml + make_automation_envelope_xml(301, RAMP)
    assert lane_names(envelopes_xml, reverb_xml + second_reverb_xml) == [
        "Reverb: Room Size",
        "Reverb: Room Size (2)",
    ]


def lane_fingerprint(breakpoints: tuple[tuple[float, float], ...], first_event_id: int = 0) -> str:
    envelope_xml = make_automation_envelope_xml(VOLUME_TARGET_ID, breakpoints, first_event_id)
    [lane] = summarize_lanes(envelope_xml)
    return lane.breakpoints_fingerprint


def test_fingerprint_changes_when_a_breakpoint_moves() -> None:
    assert lane_fingerprint(RAMP) != lane_fingerprint(((0.0, 0.5), (32.0, 1.0)))


def test_fingerprint_ignores_event_ids_live_renumbers_on_every_save() -> None:
    assert lane_fingerprint(RAMP, first_event_id=0) == lane_fingerprint(RAMP, first_event_id=40)
