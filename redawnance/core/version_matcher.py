"""Spot when the working project is back where an earlier version was (e.g. after undoing).

The same music means the set says the same (tempo, tracks, devices, notes, mixer, automation)
and the project's samples it plays hold the same audio: a take recorded again under its old
name sounds different. Settings inside plugins are stored in a form that can't be compared.
"""

from collections.abc import Iterable

from redawnance.core.change_summarizer import has_musical_changes
from redawnance.core.models.file_manifest import FileManifest
from redawnance.core.models.project_summary import ProjectSummary
from redawnance.core.models.snapshot import Snapshot
from redawnance.core.models.version_match import VersionMatch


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
        if (
            older is not None
            and not has_musical_changes(older, summary)
            and _plays_the_same_samples(snapshot.manifest, manifest, summary)
        ):
            return VersionMatch(snapshot, is_exact=False)
    return None


def _plays_the_same_samples(
    older: FileManifest, manifest: FileManifest, summary: ProjectSummary
) -> bool:
    """Each sample of the project the set plays has the content it had then. A sample outside
    the project is in neither list: what it holds is not known, as it is not kept."""
    return all(
        path not in manifest.pending and manifest.entries.get(path) == older.entries.get(path)
        for path in summary.sample_paths
    )
