from dawlogue.core.changes.tracks import describe_track_changes
from dawlogue.core.models.project_summary import MixerSummary, TrackKind, TrackSummary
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


def test_repeated_track_names_get_the_track_type_and_then_a_number() -> None:
    quiet, loud = MixerSummary(volume=0.5), MixerSummary(volume=1.0)
    old_tracks = (
        make_track("1", "Bass", TrackKind.GROUP, mixer=quiet),
        make_track("2", "Right", mixer=quiet),
        make_track("3", "Right", mixer=quiet),
        make_track("4", "Vox", mixer=quiet),
    )
    new_tracks = tuple(
        make_track(track.track_id, track.name, track.kind, mixer=loud) for track in old_tracks
    )
    assert track_lines(old_tracks, new_tracks) == [
        "'Bass': volume -6.0 → 0.0 dB",
        "'Right' (audio 1): volume -6.0 → 0.0 dB",
        "'Right' (audio 2): volume -6.0 → 0.0 dB",
        "'Vox': volume -6.0 → 0.0 dB",
    ]


def test_sends_are_named_after_the_return_tracks_in_lives_order() -> None:
    def tracks(send_a: float, send_b: float) -> tuple[TrackSummary, ...]:
        return (
            make_track("1", "Vox", mixer=MixerSummary(sends=(send_a, send_b))),
            make_track("2", "A-Reverb", TrackKind.RETURN),
            make_track("3", "Slap Delay", TrackKind.RETURN),
        )

    assert track_lines(tracks(0.0, 0.0), tracks(1.0, 0.5)) == [
        "'Vox': send to 'A-Reverb' -inf → 0.0 dB",
        "'Vox': send to 'Slap Delay' -inf → -6.0 dB",
    ]


def test_same_name_with_different_types_gets_just_the_type() -> None:
    old_tracks = (make_track("1", "Bass", TrackKind.GROUP), make_track("2", "Bass", TrackKind.MIDI))
    new_tracks = (
        make_track("1", "Bass", TrackKind.GROUP, is_active=False),
        make_track("2", "Bass", TrackKind.MIDI, is_active=False),
    )
    assert track_lines(old_tracks, new_tracks) == [
        "Deactivated track 'Bass' (group)",
        "Deactivated track 'Bass' (MIDI)",
    ]
