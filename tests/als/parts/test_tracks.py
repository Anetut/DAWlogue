import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.parts.tracks import summarize_tracks
from ableton_vcs.core.models.project_summary import TrackKind, TrackSummary
from tests.builders.als_files import (
    make_als_xml,
    make_automation_envelope_xml,
    make_native_device_xml,
    make_parameter_xml,
    make_sample_clip_xml,
    make_track_xml,
)


def summarize_set_tracks(tracks_xml: str) -> list[TrackSummary]:
    live_set = ElementTree.fromstring(make_als_xml(tracks_xml=tracks_xml)).find("LiveSet")
    assert live_set is not None
    return summarize_tracks(live_set, live_set.find("MainTrack"))


def test_reads_tracks_with_kind_and_name_then_the_main_track() -> None:
    keys_xml = make_track_xml("MidiTrack", 3, "Keys")
    tracks = summarize_set_tracks(keys_xml + make_track_xml("ReturnTrack", 7, "Reverb Bus"))
    assert [(track.track_id, track.name, track.kind) for track in tracks] == [
        ("3", "Keys", TrackKind.MIDI),
        ("7", "Reverb Bus", TrackKind.RETURN),
        ("0", "Main", TrackKind.MAIN),
    ]


def test_reads_track_activator_and_deactivated_clips() -> None:
    clips_xml = make_sample_clip_xml("a.wav") + make_sample_clip_xml("b.wav", is_deactivated=True)
    tracks_xml = make_track_xml("AudioTrack", 1, "Vox", clips_xml=clips_xml, is_active=False)
    [track, _main] = summarize_set_tracks(tracks_xml)
    assert not track.is_active
    assert (track.clip_count, track.deactivated_clip_count) == (2, 1)


def test_missing_activator_means_active() -> None:
    track_xml = make_track_xml("AudioTrack", 1, "Vox").replace(
        '<Speaker><Manual Value="true" /></Speaker>', ""
    )
    [track, _main] = summarize_set_tracks(track_xml)
    assert track.is_active


def test_track_carries_its_devices_and_automation() -> None:
    tracks_xml = make_track_xml(
        "AudioTrack",
        1,
        "Vox",
        devices_xml=make_native_device_xml("Reverb"),
        mixer_xml=make_parameter_xml("Pan", 100),
        envelopes_xml=make_automation_envelope_xml(100, ((0.0, -1.0), (8.0, 1.0))),
    )
    [track, _main] = summarize_set_tracks(tracks_xml)
    assert [device.name for device in track.devices] == ["Reverb"]
    assert [lane.parameter_name for lane in track.automations] == ["Pan"]
