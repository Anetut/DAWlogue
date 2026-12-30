from redawnance.core.changes.tracks import describe_track_changes
from redawnance.core.models.change_summary import ChangeGroupKind
from redawnance.core.models.project_summary import MixerSummary, TrackKind, TrackSummary
from tests.builders.summaries import make_project_summary, make_track


def track_groups(
    older: tuple[TrackSummary, ...], newer: tuple[TrackSummary, ...]
) -> list[tuple[str, list[str]]]:
    """(title, lines) per group: "Tracks" for tracks added or removed, else the track's name."""
    groups = describe_track_changes(
        make_project_summary(tracks=older), make_project_summary(tracks=newer)
    )
    return [(group.title, list(group.lines)) for group in groups]


def test_added_and_removed_tracks_are_one_group_renamed_ones_their_own() -> None:
    groups = track_groups(
        (make_track("1", "Drums"), make_track("2", "Bass")),
        (make_track("1", "Beat"), make_track("3", "Keys")),
    )
    assert groups == [
        ("Tracks", ["Added audio track 'Keys'", "Removed audio track 'Bass'"]),
        ("Beat", ["Renamed from 'Drums'"]),
    ]


def test_a_changed_track_is_a_track_group_and_unchanged_tracks_have_none() -> None:
    older = make_project_summary(tracks=(make_track("1", "Vox"), make_track("2", "Drums")))
    newer = make_project_summary(
        tracks=(make_track("1", "Vox", is_active=False), make_track("2", "Drums"))
    )
    [group] = describe_track_changes(older, newer)
    assert (group.kind, group.title, group.lines) == (
        ChangeGroupKind.TRACK,
        "Vox",
        ("Deactivated",),
    )


def test_midi_tracks_are_named_in_capitals() -> None:
    assert track_groups((), (make_track("5", "Keys", TrackKind.MIDI),)) == [
        ("Tracks", ["Added MIDI track 'Keys'"])
    ]


def test_reports_track_activated_and_deactivated() -> None:
    groups = track_groups(
        (make_track("1", "Drums"), make_track("2", "REC", is_active=False)),
        (make_track("1", "Drums", is_active=False), make_track("2", "REC")),
    )
    assert groups == [("Drums", ["Deactivated"]), ("REC", ["Activated"])]


def test_reports_color_change_only_when_both_colors_are_known() -> None:
    assert track_groups((make_track(color="3"),), (make_track(color="15"),)) == [
        ("Vox", ["Color changed"])
    ]
    assert track_groups((make_track(color=None),), (make_track(color="15"),)) == []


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
    assert [title for title, _ in track_groups(old_tracks, new_tracks)] == [
        "Bass",
        "Right (audio 1)",
        "Right (audio 2)",
        "Vox",
    ]


def test_sends_are_named_after_the_return_tracks_in_lives_order() -> None:
    def tracks(send_a: float, send_b: float) -> tuple[TrackSummary, ...]:
        return (
            make_track("1", "Vox", mixer=MixerSummary(sends=(send_a, send_b))),
            make_track("2", "A-Reverb", TrackKind.RETURN),
            make_track("3", "Slap Delay", TrackKind.RETURN),
        )

    assert track_groups(tracks(0.0, 0.0), tracks(1.0, 0.5)) == [
        (
            "Vox",
            ["Send to 'A-Reverb' -inf → 0.0 dB", "Send to 'Slap Delay' -inf → -6.0 dB"],
        )
    ]


def test_same_name_with_different_types_gets_just_the_type() -> None:
    old_tracks = (make_track("1", "Bass", TrackKind.GROUP), make_track("2", "Bass", TrackKind.MIDI))
    new_tracks = (
        make_track("1", "Bass", TrackKind.GROUP, is_active=False),
        make_track("2", "Bass", TrackKind.MIDI, is_active=False),
    )
    assert [title for title, _ in track_groups(old_tracks, new_tracks)] == [
        "Bass (group)",
        "Bass (MIDI)",
    ]
