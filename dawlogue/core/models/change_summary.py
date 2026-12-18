"""What changed between two versions of a project: short sentences, grouped by subject."""

from dataclasses import dataclass
from enum import StrEnum


class ChangeGroupKind(StrEnum):
    SONG = "song"  # tempo, time signature, locators
    TRACKS = "tracks"  # tracks added or removed
    TRACK = "track"  # one track that is in both versions: its own changes
    FILES = "files"  # samples the set uses, and the project's files
    GENERAL = "general"  # lines without a group, as in records made before groups existed


@dataclass(frozen=True, slots=True)
class ChangeGroup:
    """Changes about one thing, e.g. one track. The title is said once, not on every line."""

    kind: ChangeGroupKind
    title: str  # "Song", "Tracks", the track's name, "Samples and files"; empty for GENERAL
    lines: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ChangeSummary:
    """Groups in the order they are shown: song, tracks, each changed track, samples and files."""

    groups: tuple[ChangeGroup, ...]

    @property
    def lines(self) -> tuple[str, ...]:
        """Every change as one plain sentence; a track's lines start with the track's name."""
        return tuple(
            f"{group.title}: {line}" if group.kind is ChangeGroupKind.TRACK else line
            for group in self.groups
            for line in group.lines
        )
