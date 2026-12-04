from ableton_vcs.core.changes.tracks import describe_track_changes
from ableton_vcs.core.models.project_summary import TrackKind, TrackSummary
from tests.builders.summaries import make_project_summary, make_track


def track_lines(older: tuple[TrackSummary, ...], newer: tuple[TrackSummary, ...]) -> list[str]:
    return describe_track_changes(
        make_project_summary(tracks=older), make_project_summary(tracks=newer)
    )


def test_reports_added_removed_and_renamed_tracks() -> None:
    lines = track_lines(
        (make_track("1", "Drums"), make_track("2", "Bass")),
        (make_track("1", "Beat"), make_track("3", "Keys")),
    )
    assert "Added audio track 'Keys'" in lines
    assert "Removed audio track 'Bass'" in lines
    assert "Renamed track 'Drums' → 'Beat'" in lines


def test_midi_tracks_are_named_in_capitals() -> None:
    assert track_lines((), (make_track("5", "Keys", TrackKind.MIDI),)) == [
        "Added MIDI track 'Keys'"
    ]


def test_reports_track_activated_and_deactivated() -> None:
    lines = track_lines(
        (make_track("1", "Drums"), make_track("2", "REC", is_active=False)),
        (make_track("1", "Drums", is_active=False), make_track("2", "REC")),
    )
    assert lines == ["Deactivated track 'Drums'", "Activated track 'REC'"]


def test_reports_color_change_only_when_both_colors_are_known() -> None:
    assert track_lines((make_track(color="3"),), (make_track(color="15"),)) == [
        "'Vox': color changed"
    ]
    assert track_lines((make_track(color=None),), (make_track(color="15"),)) == []
