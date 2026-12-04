"""Read the MIDI notes of a track's arrangement and session clips.

Notes are grouped per pitch: <KeyTrack><MidiKey Value="60"/><Notes><MidiNoteEvent Time=…/>.
Times are relative to the clip, so moving a clip leaves its notes unchanged. Take-lane clips
(Live 12 comping) are alternatives that are not playing, so they are left out.

A set can hold thousands of notes and every snapshot keeps them, so each note is stored as a short
fingerprint: enough to count notes added and removed, at a fraction of the space.
"""

import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.fingerprints import fingerprint
from ableton_vcs.als.xml_values import value_at

_CLIP_CONTAINER_XML_TAGS = ("ArrangerAutomation", "ClipSlotList")
_NOTE_FINGERPRINT_LENGTH = 8


def read_notes(track_element: ElementTree.Element) -> list[str]:
    """One fingerprint per note (pitch, time, length, velocity), sorted; equal notes repeat."""
    notes = [
        _fingerprint_note(pitch, note)
        for container_tag in _CLIP_CONTAINER_XML_TAGS
        for container in track_element.iter(container_tag)
        for clip in container.iter("MidiClip")
        for key_track in clip.iter("KeyTrack")
        if (pitch := value_at(key_track, "MidiKey")) is not None
        for note in key_track.iter("MidiNoteEvent")
    ]
    return sorted(notes)


def _fingerprint_note(pitch: str, note: ElementTree.Element) -> str:
    # The values are kept as Live wrote them, so an untouched note always gives the same text.
    description = f"{pitch} {note.get('Time')} {note.get('Duration')} {note.get('Velocity')}"
    return fingerprint([description], length=_NOTE_FINGERPRINT_LENGTH)
