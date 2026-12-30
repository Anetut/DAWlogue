"""Describe a whole project, for its first snapshot: there is no earlier version to compare with.

The same groups as a change summary, so the first version reads like the others: the song (with
an overview line first, which the history card shows), every track, then samples and files.
"""

from redawnance.core.changes.song import format_bpm
from redawnance.core.changes.wording import (
    FILES_GROUP_TITLE,
    SONG_GROUP_TITLE,
    TRACKS_GROUP_TITLE,
    count,
    format_bar,
    track_kind_name,
)
from redawnance.core.models.change_summary import ChangeGroup, ChangeGroupKind
from redawnance.core.models.project_summary import ProjectSummary, TrackKind, TrackSummary

# These hold no clips of their own, so "0 clips" would only be noise.
_TRACK_KINDS_WITHOUT_CLIPS = frozenset({TrackKind.GROUP, TrackKind.RETURN, TrackKind.MAIN})


def describe_project(summary: ProjectSummary | None, file_count: int) -> list[ChangeGroup]:
    """`summary` is None when the set could not be read: then only the files are described."""
    song_lines = [_overview(summary, file_count)]
    file_lines = [count(file_count, "file")]
    track_lines: list[str] = []
    if summary is not None:
        song_lines += _song_facts(summary)
        track_lines = [line for track in summary.tracks if (line := _describe_track(track))]
        file_lines = [*_sample_lines(summary), *file_lines]
    groups = [ChangeGroup(ChangeGroupKind.SONG, SONG_GROUP_TITLE, tuple(song_lines))]
    if track_lines:
        groups.append(ChangeGroup(ChangeGroupKind.TRACKS, TRACKS_GROUP_TITLE, tuple(track_lines)))
    groups.append(ChangeGroup(ChangeGroupKind.FILES, FILES_GROUP_TITLE, tuple(file_lines)))
    return groups


def _overview(summary: ProjectSummary | None, file_count: int) -> str:
    """ "First snapshot: 27 tracks, 190 BPM, 168 files": the line the history card shows."""
    details = []
    if summary is not None:
        details.append(count(summary.track_count, "track"))
        if summary.tempo_bpm is not None:
            details.append(f"{format_bpm(summary.tempo_bpm)} BPM")
    details.append(count(file_count, "file"))
    return f"First snapshot: {', '.join(details)}"


def _song_facts(summary: ProjectSummary) -> list[str]:
    lines = []
    if summary.saved_with:
        lines.append(f"Saved with {summary.saved_with}")
    if summary.time_signature:
        lines.append(f"Time signature {summary.time_signature}")
    if summary.locators:
        locators = sorted(summary.locators, key=lambda locator: locator.time_beats)
        places = [
            f"{locator.name} ({format_bar(locator.time_beats, summary.time_signature)})"
            for locator in locators
        ]
        lines.append(f"Locators: {', '.join(places)}")
    return lines


def _describe_track(track: TrackSummary) -> str | None:
    """ "Guitar (audio): 12 clips · GTune, EQ Eight · off". The main track only with devices."""
    if track.kind is TrackKind.MAIN and not track.devices:
        return None
    parts = []
    if track.kind not in _TRACK_KINDS_WITHOUT_CLIPS:
        parts.append(count(track.clip_count, "clip"))
    if track.devices:
        parts.append(", ".join(device.name for device in track.devices))
    if not track.is_active:
        parts.append("off")
    description = f"{track.name} ({track_kind_name(track.kind)})"
    return f"{description}: {' · '.join(parts)}" if parts else description


def _sample_lines(summary: ProjectSummary) -> list[str]:
    lines = [f"{count(len(summary.sample_paths), 'sample')} used"] if summary.sample_paths else []
    if summary.external_sample_paths:
        outside = count(len(summary.external_sample_paths), "sample")
        lines.append(f"{outside} outside the project folder: not saved")
    return lines
