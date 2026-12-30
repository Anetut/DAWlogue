"""Read the MIDI notes of a track's clips.

Notes are grouped per pitch: <KeyTrack><MidiKey Value="60"/><Notes><MidiNoteEvent Time=…/>.
Times are relative to the clip, so moving a clip leaves its notes unchanged. Take-lane clips
(Live 12 comping) are alternatives that are not playing, so they are left out.

A set can hold thousands of notes and every snapshot keeps them, so each note is stored as a short
fingerprint: enough to count notes added and removed, at a fraction of the space.

Arrangement clips also get one fingerprint of their notes *as they play in the song*: at song
positions, with loops repeated. Consolidating clips moves notes into another clip (so their clip
times change) but leaves what plays untouched, and this fingerprint shows exactly that.
"""

import xml.etree.ElementTree as ElementTree
from collections.abc import Iterator
from dataclasses import dataclass

from redawnance.core.note_set_fingerprint import fingerprint_note_set
from redawnance.daws.ableton.als.fingerprints import fingerprint
from redawnance.daws.ableton.als.xml_values import float_at, value_at

_NOTE_FINGERPRINT_LENGTH = 8
# Song positions are recalculated from clip times; rounding hides floating-point noise.
_SONG_TIME_DECIMALS = 6
# A tiny loop stretched over a long clip must not take forever to unroll.
_MAXIMUM_LOOP_REPEATS = 10_000


@dataclass(frozen=True, slots=True)
class _Note:
    pitch: str
    time: float
    duration: float
    velocity: float
    description: str  # the values as Live wrote them, so an untouched note always matches


@dataclass(frozen=True, slots=True)
class _PlayedStretch:
    """A part of the clip that plays once: clip times [clip_start, clip_end) from song_start on."""

    clip_start: float
    clip_end: float
    song_start: float


def read_session_notes(track_element: ElementTree.Element) -> list[str]:
    """One fingerprint per note of the track's session clips, sorted; equal notes repeat."""
    return sorted(
        _fingerprint_note(note)
        for slots in track_element.iter("ClipSlotList")
        for clip in slots.iter("MidiClip")
        for note in _read_clip_notes(clip)
    )


def read_clip_notes(clip: ElementTree.Element) -> list[str]:
    """One fingerprint per note (pitch, time, length, velocity), sorted; equal notes repeat."""
    return sorted(_fingerprint_note(note) for note in _read_clip_notes(clip))


def fingerprint_played_notes(clip: ElementTree.Element) -> str:
    """What the clip plays, at song positions: the same however the notes are split into clips."""
    notes = list(_read_clip_notes(clip))
    played = [
        _describe_played_note(note, stretch)
        for stretch in _played_stretches(clip)
        for note in notes
        if stretch.clip_start <= note.time < stretch.clip_end
    ]
    return fingerprint_note_set(played)


def _describe_played_note(note: _Note, stretch: _PlayedStretch) -> str:
    """Pitch, song position, length (cut off where the stretch ends) and velocity."""
    song_time = stretch.song_start + note.time - stretch.clip_start
    duration = min(note.duration, stretch.clip_end - note.time)
    return (
        f"{note.pitch} {round(song_time, _SONG_TIME_DECIMALS)} "
        f"{round(duration, _SONG_TIME_DECIMALS)} {note.velocity:g}"
    )


def _read_clip_notes(clip: ElementTree.Element) -> Iterator[_Note]:
    for key_track in clip.iter("KeyTrack"):
        pitch = value_at(key_track, "MidiKey")
        if pitch is None:
            continue
        for note in key_track.iter("MidiNoteEvent"):
            if note.get("IsEnabled") == "false":
                continue  # a muted note does not play
            yield _Note(
                pitch=pitch,
                time=float(note.get("Time", "0")),
                duration=float(note.get("Duration", "0")),
                velocity=float(note.get("Velocity", "0")),
                description=(
                    f"{pitch} {note.get('Time')} {note.get('Duration')} {note.get('Velocity')}"
                ),
            )


def _fingerprint_note(note: _Note) -> str:
    return fingerprint([note.description], length=_NOTE_FINGERPRINT_LENGTH)


def _played_stretches(clip: ElementTree.Element) -> Iterator[_PlayedStretch]:
    """From the start marker to the clip's end in the song; a looped clip repeats its loop."""
    song_start = float_at(clip, "CurrentStart") or 0.0
    song_end = float_at(clip, "CurrentEnd") or song_start
    loop = clip.find("Loop")
    loop_start = float_at(loop, "LoopStart") or 0.0
    loop_end = float_at(loop, "LoopEnd") or loop_start
    clip_start = loop_start + (float_at(loop, "StartRelative") or 0.0)
    is_looped = value_at(loop, "LoopOn") == "true" and loop_end > loop_start
    if not is_looped:
        yield _PlayedStretch(clip_start, clip_start + song_end - song_start, song_start)
        return
    position = song_start
    for _ in range(_MAXIMUM_LOOP_REPEATS):
        if position >= song_end:
            return
        stretch_end = min(loop_end, clip_start + song_end - position)
        yield _PlayedStretch(clip_start, stretch_end, position)
        position += loop_end - clip_start
        clip_start = loop_start
