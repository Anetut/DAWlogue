"""Compare two versions of a project and describe the differences in words, in groups.

This module only puts the parts together, in the order they are shown: the song (tempo, time
signature, locators), the tracks, each changed track, then samples and files. Each kind of change
is worded by its own module in `core/changes/`.
"""

from collections.abc import Mapping

from dawlogue.core.changes.files import describe_file_changes
from dawlogue.core.changes.locators import describe_locator_changes
from dawlogue.core.changes.samples import describe_sample_changes
from dawlogue.core.changes.song import (
    describe_tempo_change,
    describe_time_signature_change,
    format_bpm,
)
from dawlogue.core.changes.tracks import describe_track_changes
from dawlogue.core.changes.wording import count
from dawlogue.core.models.change_summary import ChangeGroup, ChangeGroupKind, ChangeSummary
from dawlogue.core.models.file_manifest import FileChanges
from dawlogue.core.models.project_summary import ProjectSummary

SAVED_AGAIN_LINE = "Set saved again, but nothing the app tracks changed"
SONG_GROUP_TITLE = "Song"
FILES_GROUP_TITLE = "Samples and files"


def summarize_changes(
    older: ProjectSummary | None,
    newer: ProjectSummary | None,
    file_changes: FileChanges,
    main_set_path: str | None = None,
    collected_samples: Mapping[str, str] | None = None,
) -> ChangeSummary:
    """Combine musical (from the set file) and file-level differences into one summary.

    `collected_samples` maps samples that were outside the project to their identical copies now
    inside it (Live's Collect All and Save), so they read as collected rather than replaced.
    """
    if is_only_saved_again(older, newer, file_changes, main_set_path):
        return ChangeSummary(groups=(_files_group([SAVED_AGAIN_LINE]),))
    groups: list[ChangeGroup] = []
    sample_lines: list[str] = []
    if older is not None and newer is not None:
        groups += describe_musical_changes(older, newer)
        sample_lines = describe_sample_changes(older, newer, collected_samples or {})
    groups.append(_files_group([*sample_lines, *describe_file_changes(file_changes)]))
    return ChangeSummary(groups=tuple(groups))


def is_only_saved_again(
    older: ProjectSummary | None,
    newer: ProjectSummary | None,
    file_changes: FileChanges,
    main_set_path: str | None,
) -> bool:
    """Only the main set's file differs, and nothing the app reads from it changed.

    Live rewrites the whole .als on every save: internal ids are renumbered and the selection,
    playhead and scroll positions are stored too, so the bytes differ after an undo and redo.
    """
    return (
        main_set_path is not None
        and older is not None
        and newer is not None
        and file_changes == FileChanges(modified=(main_set_path,))
        and not has_musical_changes(older, newer)
    )


def has_musical_changes(older: ProjectSummary, newer: ProjectSummary) -> bool:
    """Whether the two sets sound or look different: the song, its tracks or its samples."""
    return bool(describe_musical_changes(older, newer) or describe_sample_changes(older, newer, {}))


def describe_musical_changes(older: ProjectSummary, newer: ProjectSummary) -> list[ChangeGroup]:
    """What the set file says about the song and its tracks: empty when they are the same.

    Samples are described with the project's files (see summarize_changes).
    """
    song_lines = [
        *describe_tempo_change(older, newer),
        *describe_time_signature_change(older, newer),
        *describe_locator_changes(older, newer),
    ]
    song = [ChangeGroup(ChangeGroupKind.SONG, SONG_GROUP_TITLE, tuple(song_lines))]
    return [*(song if song_lines else []), *describe_track_changes(older, newer)]


def describe_initial_snapshot(summary: ProjectSummary | None, file_count: int) -> ChangeSummary:
    """Summary for a snapshot without a parent: describe the project as it is."""
    details = []
    if summary is not None:
        details.append(count(summary.track_count, "track"))
        if summary.tempo_bpm is not None:
            details.append(f"{format_bpm(summary.tempo_bpm)} BPM")
    details.append(count(file_count, "file"))
    line = f"First snapshot: {', '.join(details)}"
    return ChangeSummary(groups=(ChangeGroup(ChangeGroupKind.SONG, SONG_GROUP_TITLE, (line,)),))


def _files_group(lines: list[str]) -> ChangeGroup:
    return ChangeGroup(ChangeGroupKind.FILES, FILES_GROUP_TITLE, tuple(lines))
