import xml.etree.ElementTree as ElementTree

from redawnance.core.note_set_fingerprint import combine_note_set_fingerprints
from redawnance.daws.ableton.als.parts.notes import (
    fingerprint_played_notes,
    read_clip_notes,
    read_session_notes,
)
from tests.builders.als_files import Note, make_midi_clip_xml, make_track_xml

C4 = (60, 0.0, 1.0, 100)
E4 = (64, 1.0, 1.0, 100)
G4 = (67, 2.0, 1.0, 100)


def midi_clip(
    notes: tuple[Note, ...], start: float = 0, end: float = 4, **kwargs: object
) -> ElementTree.Element:
    return ElementTree.fromstring(make_midi_clip_xml(notes, start=start, end=end, **kwargs))  # type: ignore[arg-type]


def test_one_entry_per_note_and_equal_notes_repeat() -> None:
    assert len(read_clip_notes(midi_clip((C4, E4, C4)))) == 3
    assert len(set(read_clip_notes(midi_clip((C4, E4, C4))))) == 2


def test_note_entries_change_with_pitch_time_length_or_velocity() -> None:
    variations = [(61, 0.0, 1.0, 100), (60, 0.5, 1.0, 100), (60, 0.0, 2.0, 100), (60, 0.0, 1.0, 90)]
    for variation in variations:
        assert read_clip_notes(midi_clip((variation,))) != read_clip_notes(midi_clip((C4,)))


def test_moving_a_clip_leaves_its_notes_unchanged() -> None:
    assert read_clip_notes(midi_clip((C4, E4), start=0)) == read_clip_notes(
        midi_clip((C4, E4), start=16, end=20)
    )


def test_session_notes_come_from_clip_slots_only() -> None:
    track_xml = make_track_xml(
        "MidiTrack",
        1,
        "Keys",
        clips_xml=make_midi_clip_xml((C4,)),
        arrangement_clips_xml=make_midi_clip_xml((E4, G4)),
    )
    assert len(read_session_notes(ElementTree.fromstring(track_xml))) == 1


def test_played_notes_change_when_the_clip_moves() -> None:
    assert fingerprint_played_notes(midi_clip((C4,), start=0)) != fingerprint_played_notes(
        midi_clip((C4,), start=16, end=20)
    )


def test_split_clips_play_the_same_notes_as_the_whole_clip() -> None:
    whole = midi_clip((C4, E4, G4), start=8, end=12)
    first_half = midi_clip((C4, E4), start=8, end=10)
    second_half = midi_clip(((67, 0.0, 1.0, 100),), start=10, end=12)  # G4, now at clip time 0
    halves = [fingerprint_played_notes(first_half), fingerprint_played_notes(second_half)]
    assert combine_note_set_fingerprints(halves) == fingerprint_played_notes(whole)


def test_a_looped_clip_plays_its_notes_on_every_repeat() -> None:
    looped = midi_clip((C4,), start=0, end=8, loop=(0, 4))
    written_out = midi_clip((C4, (60, 4.0, 1.0, 100)), start=0, end=8)
    assert fingerprint_played_notes(looped) == fingerprint_played_notes(written_out)


def test_notes_before_the_start_marker_do_not_play() -> None:
    trimmed = midi_clip((C4, E4), start=0, end=3, start_marker=1)
    only_e4 = midi_clip(((64, 0.0, 1.0, 100),), start=0, end=3)
    assert fingerprint_played_notes(trimmed) == fingerprint_played_notes(only_e4)
