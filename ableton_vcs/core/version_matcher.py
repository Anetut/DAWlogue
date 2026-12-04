"""Spot when the working project is back where an earlier version was (e.g. after undoing)."""

from collections.abc import Iterable

from ableton_vcs.core.change_summarizer import describe_musical_changes
from ableton_vcs.core.models.file_manifest import FileManifest
from ableton_vcs.core.models.project_summary import ProjectSummary
from ableton_vcs.core.models.snapshot import Snapshot
from ableton_vcs.core.models.version_match import VersionMatch


def find_matching_version(
    candidates: Iterable[Snapshot], manifest: FileManifest, summary: ProjectSummary | None
) -> VersionMatch | None:
    """The newest candidate with identical files, or else the newest that is musically the same."""
    newest_first = sorted(candidates, key=lambda snapshot: snapshot.created_at, reverse=True)
    for snapshot in newest_first:
        if manifest.compare_to(snapshot.manifest).is_empty:
            return VersionMatch(snapshot, is_exact=True)
    if summary is None:
        return None
    for snapshot in newest_first:
        older = snapshot.project_summary
        if older is not None and not describe_musical_changes(older, summary):
            return VersionMatch(snapshot, is_exact=False)
    return None
