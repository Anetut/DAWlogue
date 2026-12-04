from dataclasses import replace

from ableton_vcs.core.change_summarizer import describe_initial_snapshot, summarize_changes
from ableton_vcs.core.models.file_manifest import FileChanges
from ableton_vcs.core.models.project_summary import (
    AutomationSummary,
    DeviceSummary,
    ProjectSummary,
    TrackKind,
    TrackSummary,
)

NO_FILE_CHANGES = FileChanges()


def make_summary(
    tempo: float = 120, tracks: tuple[TrackSummary, ...] = (), samples: tuple[str, ...] = ()
) -> ProjectSummary:
    return ProjectSummary(
        live_version="12.1",
        tempo_bpm=tempo,
        time_signature="4/4",
        tracks=tracks,
        sample_paths=samples,
    )


def make_track(
    track_id: str, name: str, devices: tuple[DeviceSummary, ...] = (), clips: int = 0
) -> TrackSummary:
    return TrackSummary(track_id, name, TrackKind.AUDIO, devices, clips)


def summary_lines(older: ProjectSummary, newer: ProjectSummary) -> tuple[str, ...]:
    return summarize_changes(older, newer, NO_FILE_CHANGES).lines


def test_reports_tempo_change() -> None:
    assert "Tempo 120 → 124.5 BPM" in summary_lines(make_summary(120), make_summary(124.5))


def test_reports_added_removed_and_renamed_tracks() -> None:
    older = make_summary(tracks=(make_track("1", "Drums"), make_track("2", "Bass")))
    newer = make_summary(tracks=(make_track("1", "Beat"), make_track("3", "Keys")))
    lines = summary_lines(older, newer)
    assert "Added audio track 'Keys'" in lines
    assert "Removed audio track 'Bass'" in lines
    assert "Renamed track 'Drums' → 'Beat'" in lines


def test_midi_tracks_are_named_in_capitals() -> None:
    keys = TrackSummary("5", "Keys", TrackKind.MIDI)
    assert "Added MIDI track 'Keys'" in summary_lines(make_summary(), make_summary(tracks=(keys,)))


def test_reports_device_changes_respecting_duplicates() -> None:
    eq = DeviceSummary("EQ Eight")
    older = make_summary(tracks=(make_track("1", "Bass", (eq,)),))
    newer = make_summary(tracks=(make_track("1", "Bass", (eq, eq)),))
    assert "'Bass': added EQ Eight" in summary_lines(older, newer)


def test_reports_changed_plugin_state() -> None:
    older = make_summary(tracks=(make_track("1", "Lead", (DeviceSummary("Serum", "aaa"),)),))
    newer = make_summary(tracks=(make_track("1", "Lead", (DeviceSummary("Serum", "bbb"),)),))
    assert "'Lead': Serum settings changed" in summary_lines(older, newer)


def test_reports_new_samples() -> None:
    older = make_summary(samples=("a.wav",))
    newer = make_summary(samples=("a.wav", "b.wav", "c.wav"))
    assert "2 new samples used" in summary_lines(older, newer)


def test_reports_file_changes() -> None:
    changes = FileChanges(added=("x.wav",), modified=("Song.als",))
    assert summarize_changes(None, None, changes).lines == ("Files: 1 added, 1 modified",)


def test_unchanged_project_says_so() -> None:
    assert summary_lines(make_summary(), make_summary()) == ("No file changes",)


def test_initial_snapshot_describes_project() -> None:
    summary = make_summary(tempo=98, tracks=(make_track("1", "Drums"),))
    assert describe_initial_snapshot(summary, file_count=3).lines == (
        "First snapshot: 1 track, 98 BPM, 3 files",
    )


def test_reports_track_activated_and_deactivated() -> None:
    older = make_summary(
        tracks=(make_track("1", "Drums"), replace(make_track("2", "REC"), is_active=False))
    )
    newer = make_summary(
        tracks=(replace(make_track("1", "Drums"), is_active=False), make_track("2", "REC"))
    )
    lines = summary_lines(older, newer)
    assert "Deactivated track 'Drums'" in lines
    assert "Activated track 'REC'" in lines


def test_reports_device_turned_off_pairing_duplicates_in_order() -> None:
    eq_on, eq_off = DeviceSummary("EQ Eight"), DeviceSummary("EQ Eight", is_on=False)
    older = make_summary(tracks=(make_track("1", "Bass", (eq_on, eq_on)),))
    newer = make_summary(tracks=(make_track("1", "Bass", (eq_on, eq_off)),))
    assert summary_lines(older, newer) == ("'Bass': EQ Eight turned off", "No file changes")


def test_reports_deactivated_clip_count() -> None:
    older = make_summary(tracks=(make_track("1", "Lead", clips=5),))
    newer = make_summary(
        tracks=(replace(make_track("1", "Lead", clips=5), deactivated_clip_count=2),)
    )
    assert "'Lead': deactivated clips 0 → 2" in summary_lines(older, newer)


def test_reports_added_removed_and_changed_automation_per_track() -> None:
    older_lanes = (
        AutomationSummary("Volume", "aaa"),
        AutomationSummary("Pan", "bbb"),
        AutomationSummary("Reverb: Room Size", "ccc"),
    )
    newer_lanes = (
        AutomationSummary("Volume", "aaa"),
        AutomationSummary("Reverb: Room Size", "ddd"),
        AutomationSummary("Send A", "eee"),
    )
    older = make_summary(tracks=(replace(make_track("1", "Lead"), automations=older_lanes),))
    newer = make_summary(tracks=(replace(make_track("1", "Lead"), automations=newer_lanes),))
    assert summary_lines(older, newer) == (
        "'Lead': automation added: Send A",
        "'Lead': automation removed: Pan",
        "'Lead': automation changed: Reverb: Room Size",
        "No file changes",
    )
