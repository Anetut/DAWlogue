import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.summary_extractor import extract_project_summary
from ableton_vcs.core.models.project_summary import ProjectSummary, TrackKind
from tests.builders.als_files import (
    make_als_xml,
    make_automation_envelope_xml,
    make_native_device_xml,
    make_parameter_xml,
    make_plugin_device_xml,
    make_sample_clip_xml,
    make_track_xml,
)


def summarize(xml: str) -> ProjectSummary:
    return extract_project_summary(ElementTree.fromstring(xml))


def test_reads_version_tempo_and_time_signature() -> None:
    summary = summarize(make_als_xml(tempo=128.5))
    assert summary.live_version == "Ableton Live 12.1"
    assert summary.tempo_bpm == 128.5
    assert summary.time_signature == "4/4"


def test_reads_tempo_from_pre_live_12_master_track() -> None:
    summary = summarize(make_als_xml(tempo=90, main_track_tag="MasterTrack"))
    assert summary.tempo_bpm == 90


def test_reads_tracks_with_kind_and_name() -> None:
    tracks_xml = make_track_xml("MidiTrack", 3, "Keys") + make_track_xml(
        "ReturnTrack", 7, "Reverb Bus"
    )
    tracks = summarize(make_als_xml(tracks_xml=tracks_xml)).tracks
    assert [(track.track_id, track.name, track.kind) for track in tracks] == [
        ("3", "Keys", TrackKind.MIDI),
        ("7", "Reverb Bus", TrackKind.RETURN),
        ("0", "Main", TrackKind.MAIN),
    ]


def test_track_count_excludes_main_track() -> None:
    summary = summarize(make_als_xml(tracks_xml=make_track_xml("AudioTrack", 1, "Vox")))
    assert summary.track_count == 1


def test_reads_native_devices_with_display_names() -> None:
    devices_xml = '<Eq8 Id="1"><UserName Value="" /></Eq8><Reverb Id="2" />'
    tracks_xml = make_track_xml("AudioTrack", 1, "Vox", devices_xml=devices_xml)
    devices = summarize(make_als_xml(tracks_xml=tracks_xml)).tracks[0].devices
    assert [device.name for device in devices] == ["EQ Eight", "Reverb"]
    assert not devices[0].is_plugin


def plugin_fingerprint(state_buffer: str, preset_id: int = 2) -> str | None:
    devices_xml = make_plugin_device_xml("Serum", state_buffer, preset_id)
    tracks_xml = make_track_xml("MidiTrack", 1, "Lead", devices_xml=devices_xml)
    [device] = summarize(make_als_xml(tracks_xml=tracks_xml)).tracks[0].devices
    assert device.name == "Serum"
    return device.plugin_state_fingerprint


def test_plugin_fingerprint_changes_only_with_plugin_state() -> None:
    assert plugin_fingerprint("AAAA") == plugin_fingerprint("AAAA")
    assert plugin_fingerprint("AAAA") != plugin_fingerprint("BBBB")


def test_plugin_fingerprint_ignores_ids_live_renumbers_on_every_save() -> None:
    # Seen in a real Live 10 set: only <VstPreset Id="5"> → Id="6" differed between two saves.
    assert plugin_fingerprint("AAAA", preset_id=5) == plugin_fingerprint("AAAA", preset_id=6)


def test_counts_clips_and_collects_samples() -> None:
    clips_xml = make_sample_clip_xml("C:/Music/Song Project/Samples/kick.wav") * 2
    tracks_xml = make_track_xml("AudioTrack", 1, "Drums", clips_xml=clips_xml)
    summary = summarize(make_als_xml(tracks_xml=tracks_xml))
    assert summary.tracks[0].clip_count == 2
    assert summary.sample_paths == ("C:/Music/Song Project/Samples/kick.wav",)


def test_missing_elements_give_partial_summary() -> None:
    summary = summarize("<Ableton><LiveSet /></Ableton>")
    assert summary.tempo_bpm is None
    assert summary.tracks == ()


def test_reads_track_activator_deactivated_clips_and_device_power() -> None:
    clips_xml = make_sample_clip_xml("a.wav") + make_sample_clip_xml("b.wav", is_deactivated=True)
    devices_xml = make_native_device_xml("Eq8") + make_native_device_xml("Reverb", is_on=False)
    tracks_xml = make_track_xml(
        "AudioTrack", 1, "Vox", devices_xml=devices_xml, clips_xml=clips_xml, is_active=False
    )
    [track, _main] = summarize(make_als_xml(tracks_xml=tracks_xml)).tracks
    assert not track.is_active
    assert (track.clip_count, track.deactivated_clip_count) == (2, 1)
    assert [(device.name, device.is_on) for device in track.devices] == [
        ("EQ Eight", True),
        ("Reverb", False),
    ]


def test_missing_switches_mean_on() -> None:
    tracks_xml = make_track_xml("AudioTrack", 1, "Vox", devices_xml='<Reverb Id="2" />')
    [track, _main] = summarize(make_als_xml(tracks_xml=tracks_xml)).tracks
    assert track.is_active
    assert track.devices[0].is_on


def test_reads_each_tracks_automation_lanes() -> None:
    tracks_xml = make_track_xml(
        "AudioTrack",
        1,
        "Vox",
        mixer_xml=make_parameter_xml("Pan", 100),
        envelopes_xml=make_automation_envelope_xml(100, ((0.0, -1.0), (8.0, 1.0))),
    )
    [track, _main] = summarize(make_als_xml(tracks_xml=tracks_xml)).tracks
    assert [lane.parameter_name for lane in track.automations] == ["Pan"]
