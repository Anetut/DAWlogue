import xml.etree.ElementTree as ElementTree

from redawnance.core.models.project_summary import ProjectSummary
from redawnance.daws.ableton.als.summary_extractor import extract_project_summary
from tests.builders.als_files import (
    make_als_xml,
    make_native_device_xml,
    make_sample_clip_xml,
    make_track_xml,
)


def summarize(xml: str) -> ProjectSummary:
    return extract_project_summary(ElementTree.fromstring(xml))


def test_reads_version_tempo_and_time_signature() -> None:
    summary = summarize(make_als_xml(tempo=128.5))
    assert summary.saved_with == "Ableton Live 12.1"
    assert summary.tempo_bpm == 128.5
    assert summary.time_signature == "4/4"


def test_reads_tempo_from_pre_live_12_master_track() -> None:
    summary = summarize(make_als_xml(tempo=90, main_track_tag="MasterTrack"))
    assert summary.tempo_bpm == 90


def test_puts_tracks_devices_and_samples_together() -> None:
    tracks_xml = make_track_xml(
        "AudioTrack",
        1,
        "Drums",
        devices_xml=make_native_device_xml("Eq8"),
        clips_xml=make_sample_clip_xml("C:/Music/Song Project/Samples/kick.wav"),
    )
    summary = summarize(make_als_xml(tracks_xml=tracks_xml))
    assert [track.name for track in summary.tracks] == ["Drums", "Main"]
    assert [device.name for device in summary.tracks[0].devices] == ["EQ Eight"]
    assert summary.sample_paths == ("C:/Music/Song Project/Samples/kick.wav",)


def test_track_count_excludes_main_and_return_tracks() -> None:
    tracks_xml = make_track_xml("AudioTrack", 1, "Vox") + make_track_xml("ReturnTrack", 2, "Reverb")
    summary = summarize(make_als_xml(tracks_xml=tracks_xml))
    assert summary.track_count == 1


def test_missing_elements_give_partial_summary() -> None:
    summary = summarize("<Ableton><LiveSet /></Ableton>")
    assert summary.tempo_bpm is None
    assert summary.tracks == ()
