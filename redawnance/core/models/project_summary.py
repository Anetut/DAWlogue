"""Musical facts extracted from a DAW's set file, used to describe what changed.

The model is DAW-neutral: each format in redawnance/daws/ fills in what its files record and
leaves the rest empty. Some comments name Ableton Live, the first DAW, to explain a field.
"""

from dataclasses import dataclass
from enum import StrEnum


class TrackKind(StrEnum):
    AUDIO = "audio"
    MIDI = "midi"
    GROUP = "group"
    RETURN = "return"
    MAIN = "main"


@dataclass(frozen=True, slots=True)
class DeviceSummary:
    """A device on a track, with a fingerprint that changes whenever its settings change.

    Plugins: a fingerprint of their opaque state blob. Built-in devices: of their parameter values.
    """

    name: str
    settings_fingerprint: str | None = None
    is_on: bool = True  # the device's power button


@dataclass(frozen=True, slots=True)
class AutomationSummary:
    """One automated parameter on a track, with a fingerprint of its breakpoints."""

    parameter_name: str  # "Volume", "Send A", "Reverb: Room Size", "Serum: Cutoff"
    breakpoints_fingerprint: str


@dataclass(frozen=True, slots=True)
class MixerSummary:
    """A track's static mixer settings. None means automated (the lane says what happens)."""

    volume: float | None = None  # linear gain: 1.0 is 0 dB
    pan: float | None = None  # -1.0 (left) … 1.0 (right)
    sends: tuple[float | None, ...] = ()  # linear gain per return track, Send A first


@dataclass(frozen=True, slots=True)
class ClipSummary:
    """An arrangement clip: where it sits, plus the clip edits that change its sound."""

    start_beat: float
    end_beat: float
    gain: float | None = None  # audio clips: linear clip gain
    transpose: float | None = None  # audio clips: semitones (fine tuning as a fraction)
    warp_fingerprint: str | None = None  # audio clips: the warp markers
    sample_path: str | None = None  # audio clips: the sample it plays (as in sample_paths)
    # MIDI clips: one fingerprint per note, as TrackSummary.notes, and one for all the notes as
    # they play in the song (see note_set_fingerprint.py). Empty/None in records made before 0.10.0.
    notes: tuple[str, ...] = ()
    played_notes_fingerprint: str | None = None


@dataclass(frozen=True, slots=True)
class TrackSummary:
    """A track and its top-level devices. `track_id` is Ableton's stable per-set track id."""

    track_id: str
    name: str
    kind: TrackKind
    devices: tuple[DeviceSummary, ...] = ()
    clip_count: int = 0
    is_active: bool = True  # the track activator (Live's mute button)
    deactivated_clip_count: int = 0  # clips switched off with "Deactivate Clip" (0 key)
    automations: tuple[AutomationSummary, ...] = ()  # arrangement automation lanes
    color: str | None = None  # Live's color index
    mixer: MixerSummary = MixerSummary()
    arrangement_clips: tuple[ClipSummary, ...] = ()
    # One short fingerprint per MIDI note (pitch, time, length, velocity), sorted. Times are
    # relative to the clip, so moving a clip does not count as changing its notes. Since 0.10.0
    # these are the session clips' notes; arrangement clips keep their own (ClipSummary.notes).
    notes: tuple[str, ...] = ()

    @property
    def all_notes(self) -> tuple[str, ...]:
        """Every MIDI note on the track, from session and arrangement clips."""
        return self.notes + tuple(note for clip in self.arrangement_clips for note in clip.notes)


@dataclass(frozen=True, slots=True)
class LocatorSummary:
    """An arrangement marker. `locator_id` stays the same when it is renamed or moved."""

    locator_id: str
    name: str
    time_beats: float


@dataclass(frozen=True, slots=True)
class ProjectSummary:
    """Everything we know about one saved set file."""

    saved_with: str | None  # the program and version that saved the set: "Ableton Live 12.1"
    tempo_bpm: float | None
    time_signature: str | None
    tracks: tuple[TrackSummary, ...]
    # Project samples are project-relative ("Samples/Recorded/take.wav"); others are absolute.
    sample_paths: tuple[str, ...]
    # Samples neither inside the project nor part of Ableton's own library: they would be missing
    # if this project were opened on another computer ("Collect All and Save" fixes that).
    external_sample_paths: tuple[str, ...] = ()
    locators: tuple[LocatorSummary, ...] = ()
    # Samples the DAW rendered itself from other material (Live's Consolidate): a clip playing
    # one of them replaced the clips it was rendered from. Empty in records older than the field.
    rendered_sample_paths: tuple[str, ...] = ()

    @property
    def track_count(self) -> int:
        """The tracks a musician counts: return tracks and the main track are not among them."""
        return sum(
            1 for track in self.tracks if track.kind not in (TrackKind.MAIN, TrackKind.RETURN)
        )
