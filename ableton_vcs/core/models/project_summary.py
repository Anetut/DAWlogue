"""Musical facts extracted from an Ableton Live Set, used to describe what changed."""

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
    """A device on a track. Plugins carry a fingerprint of their opaque state blob."""

    name: str
    plugin_state_fingerprint: str | None = None

    @property
    def is_plugin(self) -> bool:
        return self.plugin_state_fingerprint is not None


@dataclass(frozen=True, slots=True)
class TrackSummary:
    """A track and its top-level devices. `track_id` is Ableton's stable per-set track id."""

    track_id: str
    name: str
    kind: TrackKind
    devices: tuple[DeviceSummary, ...] = ()
    clip_count: int = 0


@dataclass(frozen=True, slots=True)
class ProjectSummary:
    """Everything we know about one saved .als file."""

    live_version: str | None
    tempo_bpm: float | None
    time_signature: str | None
    tracks: tuple[TrackSummary, ...]
    sample_paths: tuple[str, ...]

    @property
    def track_count(self) -> int:
        return sum(1 for track in self.tracks if track.kind is not TrackKind.MAIN)
