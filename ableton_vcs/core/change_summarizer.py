"""Compare two versions of a project and describe the differences in words.

Song-wide changes (tempo, time signature, samples, files) are described here; tracks and
locators by their own modules in `core/changes/`.
"""

from collections.abc import Mapping

from ableton_vcs.core.changes.consolidation import is_consolidated_sample
from ableton_vcs.core.changes.locators import describe_locator_changes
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
    lines += _describe_file_changes(file_changes)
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
        *_describe_tempo_change(older, newer),
        *_describe_time_signature_change(older, newer),
        *describe_locator_changes(older, newer),
        *describe_track_changes(older, newer),
        *_describe_sample_changes(older, newer, collected_samples or {}),
    ]


def describe_initial_snapshot(summary: ProjectSummary | None, file_count: int) -> ChangeSummary:
    """Summary for a snapshot without a parent: describe the project as it is."""
    details = []
    if summary is not None:
        details.append(count(summary.track_count, "track"))
        if summary.tempo_bpm is not None:
            details.append(f"{_format_bpm(summary.tempo_bpm)} BPM")
    details.append(count(file_count, "file"))
    return ChangeSummary(lines=(f"First snapshot: {', '.join(details)}",))


def _describe_tempo_change(older: ProjectSummary, newer: ProjectSummary) -> list[str]:
    if older.tempo_bpm is None or newer.tempo_bpm is None or older.tempo_bpm == newer.tempo_bpm:
        return []
    return [f"Tempo {_format_bpm(older.tempo_bpm)} → {_format_bpm(newer.tempo_bpm)} BPM"]


def _describe_time_signature_change(older: ProjectSummary, newer: ProjectSummary) -> list[str]:
    if not older.time_signature or not newer.time_signature:
        return []
    if older.time_signature == newer.time_signature:
        return []
    return [f"Time signature {older.time_signature} → {newer.time_signature}"]


def _describe_sample_changes(
    older: ProjectSummary, newer: ProjectSummary, collected_samples: Mapping[str, str]
) -> list[str]:
    # Samples rendered by Consolidate are the new clips' audio, already described with the clips.
    added_count = sum(
        1
        for path in set(newer.sample_paths) - set(older.sample_paths)
        if not is_consolidated_sample(path) and path not in collected_samples.values()
    )
    removed_count = len(set(older.sample_paths) - set(newer.sample_paths) - set(collected_samples))
    lines = []
    if collected_samples:
        lines.append(f"{count(len(collected_samples), 'sample')} collected into the project")
    if added_count:
        lines.append(f"{count(added_count, 'new sample')} used")
    if removed_count:
        lines.append(f"{count(removed_count, 'sample')} no longer used")
    return lines


def _describe_file_changes(changes: FileChanges) -> list[str]:
    parts = []
    if changes.added:
        parts.append(f"{len(changes.added)} added")
    if changes.modified:
        parts.append(f"{len(changes.modified)} modified")
    if changes.removed:
        parts.append(f"{len(changes.removed)} removed")
    return [f"Files: {', '.join(parts)}"] if parts else ["No file changes"]


def _format_bpm(bpm: float) -> str:
    return f"{bpm:g}"
