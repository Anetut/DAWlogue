import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.parts.notes import read_notes
from tests.builders.als_files import Note, make_midi_clip_xml, make_track_xml

C4 = (60, 0.0, 1.0, 100)
E4 = (64, 1.0, 1.0, 100)


def notes_of(arrangement_notes: tuple[Note, ...], start: float = 0) -> list[str]:
    clip_xml = make_midi_clip_xml(arrangement_notes, start=start, end=start + 4)
    track_xml = make_track_xml("MidiTrack", 1, "Keys", arrangement_clips_xml=clip_xml)
    return read_notes(ElementTree.fromstring(track_xml))


def test_one_entry_per_note_and_equal_notes_repeat() -> None:
    assert len(notes_of((C4, E4, C4))) == 3
    assert len(set(notes_of((C4, E4, C4)))) == 2


def test_note_entries_change_with_pitch_time_length_or_velocity() -> None:
    variations = [(61, 0.0, 1.0, 100), (60, 0.5, 1.0, 100), (60, 0.0, 2.0, 100), (60, 0.0, 1.0, 90)]
    for variation in variations:
        assert notes_of((variation,)) != notes_of((C4,))


def test_moving_a_clip_leaves_its_notes_unchanged() -> None:
    assert notes_of((C4, E4), start=0) == notes_of((C4, E4), start=16)


def test_session_clip_notes_count_too() -> None:
    track_xml = make_track_xml("MidiTrack", 1, "Keys", clips_xml=make_midi_clip_xml((C4,)))
    assert len(read_notes(ElementTree.fromstring(track_xml))) == 1
