from dataclasses import replace
from typing import Any

from redawnance.core.changes.project_overview import describe_project
from redawnance.core.models.change_summary import ChangeGroupKind
from redawnance.core.models.project_summary import DeviceSummary, LocatorSummary, TrackKind
from tests.builders.summaries import make_project_summary, make_track


def groups_of(**summary_fields: Any) -> dict[str, list[str]]:
    summary = make_project_summary(**summary_fields)
    return {group.title: list(group.lines) for group in describe_project(summary, file_count=5)}


def test_the_song_starts_with_the_overview_line_the_history_card_shows() -> None:
    song = groups_of(tempo=98, tracks=(make_track(),))["Song"]
    assert song == [
        "First snapshot: 1 track, 98 BPM, 5 files",
        "Saved with 12.1",
        "Time signature 4/4",
    ]


def test_locators_are_listed_in_song_order_with_their_bar() -> None:
    locators = (LocatorSummary("2", "Drop", 64), LocatorSummary("1", "Intro", 0))
    assert groups_of(locators=locators)["Song"][-1] == "Locators: Intro (bar 1), Drop (bar 17)"


def test_each_track_with_its_type_clips_devices_and_whether_it_is_off() -> None:
    tracks = (
        make_track("1", "Guitar", clip_count=12, devices=(DeviceSummary("GTune"),)),
        make_track("2", "Keys", TrackKind.MIDI, clip_count=1, is_active=False),
        make_track("3", "Drums", TrackKind.GROUP),
        make_track("4", "A-Reverb", TrackKind.RETURN, devices=(DeviceSummary("Reverb"),)),
        make_track("5", "Main", TrackKind.MAIN),
    )
    assert groups_of(tracks=tracks)["Tracks"] == [
        "Guitar (audio): 12 clips · GTune",
        "Keys (MIDI): 1 clip · off",
        "Drums (group)",
        "A-Reverb (return): Reverb",
    ]


def test_the_main_track_is_listed_once_it_has_devices() -> None:
    main = make_track("5", "Main", TrackKind.MAIN, devices=(DeviceSummary("Limiter"),))
    assert groups_of(tracks=(main,))["Tracks"] == ["Main (main): Limiter"]


def test_samples_outside_the_project_are_pointed_out() -> None:
    summary = replace(
        make_project_summary(samples=("Samples/a.wav", "D:/b.wav")),
        external_sample_paths=("D:/b.wav",),
    )
    files = [group for group in describe_project(summary, 5) if group.kind is ChangeGroupKind.FILES]
    assert list(files[0].lines) == [
        "2 samples used",
        "1 sample outside the project folder: not saved",
        "5 files",
    ]


def test_an_unreadable_set_still_counts_the_files() -> None:
    groups = describe_project(None, file_count=2)
    assert [(group.title, list(group.lines)) for group in groups] == [
        ("Song", ["First snapshot: 2 files"]),
        ("Samples and files", ["2 files"]),
    ]
