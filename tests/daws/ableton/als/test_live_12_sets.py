"""Reading sets that Ableton Live 12 really wrote (see tests/builders/live_12_project.py)."""

import pytest

from redawnance.core.change_summarizer import describe_musical_changes
from redawnance.core.models.project_summary import ProjectSummary, TrackKind, TrackSummary
from redawnance.daws.ableton.ableton_live import AbletonLive
from tests.builders.live_12_project import SAVES, save_path


def summarize_save(save_number: int) -> ProjectSummary:
    return AbletonLive().read_set_summary(save_path(save_number))


def find_track(summary: ProjectSummary, name: str) -> TrackSummary:
    return next(track for track in summary.tracks if track.name == name)


@pytest.mark.parametrize("save_number", range(1, len(SAVES) + 1))
def test_reads_every_save(save_number: int) -> None:
    summary = summarize_save(save_number)
    assert summary.saved_with == "Ableton Live 12.4.16"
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
    groups = describe_musical_changes(summarize_save(3), summarize_save(4))
    assert [(group.title, list(group.lines)) for group in groups] == [
        ("Song", ["Tempo 120 → 128 BPM", "Locator 'Drop' added at bar 7"]),
        ("Tracks", ["Added audio track '3-tone-c'"]),
        (
            "Lead",
            [
                "Renamed from '1-Kuti Keys'",
                "Added Reverb",
                "Kuti Keys settings changed",
                "Sloppy Delay settings changed",
                "Notes 2 added",
            ],
        ),
        (
            "2-tone-a",
            [
                "Deactivated",
                "EQ Eight turned off",
                "1 clip moved or resized",
                "Warp markers changed on 1 clip",
                "Automation added: Track On/Off",
            ],
        ),
    ]
