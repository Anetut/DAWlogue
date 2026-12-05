"""Compare two versions of a project and describe the differences in words.

This module only puts the parts together, in the order they are shown; each kind of change is
worded by its own module in `core/changes/` (song, locators, tracks, samples, files).
"""

from collections.abc import Mapping

from ableton_vcs.core.changes.files import describe_file_changes
from ableton_vcs.core.changes.locators import describe_locator_changes
from ableton_vcs.core.changes.samples import describe_sample_changes
from ableton_vcs.core.changes.song import (
    describe_tempo_change,
    describe_time_signature_change,
    format_bpm,
)
from ableton_vcs.core.changes.tracks import describe_track_changes
from ableton_vcs.core.changes.wording import count
from ableton_vcs.core.models.change_summary import ChangeSummary
from ableton_vcs.core.models.file_manifest import FileChanges
from ableton_vcs.core.models.project_summary import ProjectSummary

SAVED_AGAIN_LINE = "Saved again in Live, but nothing the app tracks changed"


def summarize_changes(
    older: ProjectSummary | None,
    newer: ProjectSummary | None,
    file_changes: FileChanges,
    main_set_path: str | None = None,
    collected_samples: Mapping[str, str] | None = None,
) -> ChangeSummary:
    """Combine musical (from .als) and file-level differences into one summary.

    `collected_samples` maps samples that were outside the project to their identical copies now
    inside it (Live's Collect All and Save), so they read as collected rather than replaced.
    """
    if is_only_saved_again(older, newer, file_changes, main_set_path):
        return ChangeSummary(lines=(SAVED_AGAIN_LINE,))
    lines: list[str] = []
    if older is not None and newer is not None:
        lines += describe_musical_changes(older, newer, collected_samples or {})
    lines += describe_file_changes(file_changes)
    return ChangeSummary(lines=tuple(lines))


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
        and not describe_musical_changes(older, newer)
    )


def describe_musical_changes(
    older: ProjectSummary,
    newer: ProjectSummary,
    collected_samples: Mapping[str, str] | None = None,
) -> list[str]:
    """Only what the .als says: empty when the two sets sound and look the same."""
    return [
        *describe_tempo_change(older, newer),
        *describe_time_signature_change(older, newer),
        *describe_locator_changes(older, newer),
        *describe_track_changes(older, newer),
        *describe_sample_changes(older, newer, collected_samples or {}),
    ]


def describe_initial_snapshot(summary: ProjectSummary | None, file_count: int) -> ChangeSummary:
    """Summary for a snapshot without a parent: describe the project as it is."""
    details = []
    if summary is not None:
        details.append(count(summary.track_count, "track"))
        if summary.tempo_bpm is not None:
            details.append(f"{format_bpm(summary.tempo_bpm)} BPM")
    details.append(count(file_count, "file"))
    return ChangeSummary(lines=(f"First snapshot: {', '.join(details)}",))
