"""Reading sets that Ableton Live 12 really wrote (see tests/builders/live_12_project.py)."""

import pytest

from dawlogue.als.als_reader import read_als_file
from dawlogue.als.summary_extractor import extract_project_summary
from dawlogue.core.change_summarizer import describe_musical_changes
from dawlogue.core.models.project_summary import ProjectSummary, TrackKind, TrackSummary
from tests.builders.live_12_project import SAVES, save_path


def summarize_save(save_number: int) -> ProjectSummary:
    return extract_project_summary(read_als_file(save_path(save_number)))


def find_track(summary: ProjectSummary, name: str) -> TrackSummary:
    return next(track for track in summary.tracks if track.name == name)


@pytest.mark.parametrize("save_number", range(1, len(SAVES) + 1))
def test_reads_every_save(save_number: int) -> None:
    summary = summarize_save(save_number)
    assert summary.live_version == "Ableton Live 12.4.16"
    assert summary.time_signature == "4/4"


def test_reads_tracks_devices_and_locators() -> None:
    summary = summarize_save(3)
    assert summary.tempo_bpm == 120
    assert [(track.name, track.kind) for track in summary.tracks] == [
        ("1-Kuti Keys", TrackKind.MIDI),
        ("2-tone-a", TrackKind.AUDIO),
        ("A-Reverb", TrackKind.RETURN),
        ("B-Delay", TrackKind.RETURN),
        ("Main", TrackKind.MAIN),
    ]
    keys = find_track(summary, "1-Kuti Keys")
    assert [device.name for device in keys.devices] == ["Kuti Keys", "Sloppy Delay"]
    assert [len(clip.notes) for clip in keys.arrangement_clips] == [4]
    assert [(locator.name, locator.time_beats) for locator in summary.locators] == [("Intro", 12)]


def test_reads_collected_sample_as_project_path() -> None:
    summary = summarize_save(3)
    assert "Samples/Imported/tone-a.wav" in summary.sample_paths
    assert summary.external_sample_paths == ()


def test_reads_on_off_states_and_pan() -> None:
    summary = summarize_save(4)
    tone_a = find_track(summary, "2-tone-a")
    assert not tone_a.is_active
    assert (tone_a.devices[0].name, tone_a.devices[0].is_on) == ("EQ Eight", False)
    assert find_track(summary, "3-tone-c").mixer.pan == pytest.approx(-0.18)


def test_describes_the_changes_between_two_saves() -> None:
    assert describe_musical_changes(summarize_save(3), summarize_save(4), {}) == [
        "Tempo 120 → 128 BPM",
        "Locator 'Drop' added at bar 7",
        "Added audio track '3-tone-c'",
        "Renamed track '1-Kuti Keys' → 'Lead'",
        "'Lead': added Reverb",
        "'Lead': Kuti Keys settings changed",
        "'Lead': Sloppy Delay settings changed",
        "'Lead': notes 2 added",
        "Deactivated track '2-tone-a'",
        "'2-tone-a': EQ Eight turned off",
        "'2-tone-a': 1 clip moved or resized",
        "'2-tone-a': warp markers changed on 1 clip",
        "'2-tone-a': automation added: Track On/Off",
        "1 new sample used",
    ]
