from dataclasses import replace

from ableton_vcs.core.models.file_manifest import FileEntry, FileManifest
from ableton_vcs.core.models.project_summary import ProjectSummary
from ableton_vcs.core.models.snapshot import Snapshot
from ableton_vcs.core.version_matcher import find_matching_version
from tests.builders.snapshots import make_snapshot
from tests.builders.summaries import make_project_summary


def manifest_with_set(set_hash: str) -> FileManifest:
    return FileManifest({"Song.als": FileEntry(set_hash, 100)})


def version(
    label: str, set_hash: str, summary: ProjectSummary | None, minutes_after_start: int = 0
) -> Snapshot:
    snapshot = make_snapshot(label, label=label, minutes_after_start=minutes_after_start)
    return replace(snapshot, manifest=manifest_with_set(set_hash), project_summary=summary)


def test_identical_files_are_an_exact_match() -> None:
    v10 = version("v1.0", "aaa", make_project_summary(tempo=120))
    match = find_matching_version([v10], manifest_with_set("aaa"), make_project_summary(tempo=120))
    assert match is not None
    assert (match.snapshot.label, match.is_exact) == ("v1.0", True)


def test_same_music_in_a_differently_saved_set_is_a_musical_match() -> None:
    v10 = version("v1.0", "aaa", make_project_summary(tempo=120))
    match = find_matching_version([v10], manifest_with_set("bbb"), make_project_summary(tempo=120))
    assert match is not None
    assert (match.snapshot.label, match.is_exact) == ("v1.0", False)


def test_different_music_is_no_match() -> None:
    v10 = version("v1.0", "aaa", make_project_summary(tempo=120))
    current = make_project_summary(tempo=124)
    assert find_matching_version([v10], manifest_with_set("bbb"), current) is None


def test_an_exact_match_wins_over_a_newer_musical_one() -> None:
    summary = make_project_summary(tempo=120)
    v10 = version("v1.0", "aaa", summary, minutes_after_start=0)
    v12 = version("v1.2", "ccc", summary, minutes_after_start=2)
    match = find_matching_version([v10, v12], manifest_with_set("aaa"), summary)
    assert match is not None
    assert match.snapshot.label == "v1.0"


def test_the_newest_of_several_musical_matches_is_named() -> None:
    summary = make_project_summary(tempo=120)
    v10 = version("v1.0", "aaa", summary, minutes_after_start=0)
    v12 = version("v1.2", "ccc", summary, minutes_after_start=2)
    match = find_matching_version([v10, v12], manifest_with_set("zzz"), summary)
    assert match is not None
    assert match.snapshot.label == "v1.2"


def test_an_unreadable_set_can_only_match_exactly() -> None:
    v10 = version("v1.0", "aaa", None)
    assert find_matching_version([v10], manifest_with_set("bbb"), None) is None
