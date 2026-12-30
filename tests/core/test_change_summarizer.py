from redawnance.core.change_summarizer import describe_initial_snapshot, summarize_changes
from redawnance.core.models.change_summary import ChangeGroup, ChangeGroupKind
from redawnance.core.models.file_manifest import FileChanges
from redawnance.core.models.project_summary import LocatorSummary, ProjectSummary
from tests.builders.summaries import make_project_summary, make_track

NO_FILE_CHANGES = FileChanges()


def summary_lines(older: ProjectSummary, newer: ProjectSummary) -> tuple[str, ...]:
    return summarize_changes(older, newer, NO_FILE_CHANGES).lines


def test_reports_tempo_change() -> None:
    older, newer = make_project_summary(120), make_project_summary(124.5)
    assert "Tempo 120 → 124.5 BPM" in summary_lines(older, newer)


def test_reports_new_samples() -> None:
    older = make_project_summary(samples=("a.wav",))
    newer = make_project_summary(samples=("a.wav", "b.wav", "c.wav"))
    assert "2 new samples used" in summary_lines(older, newer)


def test_reports_file_changes() -> None:
    changes = FileChanges(added=("x.wav",), modified=("Song.als",))
    assert summarize_changes(None, None, changes).lines == ("Files: 1 added, 1 modified",)


def test_unchanged_project_says_so() -> None:
    assert summary_lines(make_project_summary(), make_project_summary()) == ("No file changes",)


def test_groups_come_in_order_song_tracks_each_track_then_files() -> None:
    older = make_project_summary(
        tempo=120, tracks=(make_track("1", "Vox"),), samples=("Samples/a.wav",)
    )
    newer = make_project_summary(
        tempo=124,
        tracks=(make_track("1", "Lead Vox"), make_track("2", "Bass")),
        locators=(LocatorSummary("1", "Drop", 64),),
        samples=("Samples/a.wav", "Samples/b.wav"),
    )
    summary = summarize_changes(older, newer, FileChanges(added=("Samples/b.wav",)))
    assert summary.groups == (
        ChangeGroup(
            ChangeGroupKind.SONG, "Song", ("Tempo 120 → 124 BPM", "Locator 'Drop' added at bar 17")
        ),
        ChangeGroup(ChangeGroupKind.TRACKS, "Tracks", ("Added audio track 'Bass'",)),
        ChangeGroup(ChangeGroupKind.TRACK, "Lead Vox", ("Renamed from 'Vox'",)),
        ChangeGroup(
            ChangeGroupKind.FILES, "Samples and files", ("1 new sample used", "Files: 1 added")
        ),
    )


def test_flat_lines_name_the_track_once_per_line() -> None:
    older = make_project_summary(tracks=(make_track("1", "Vox"),))
    newer = make_project_summary(tracks=(make_track("1", "Vox", is_active=False),))
    assert summary_lines(older, newer) == ("Vox: Deactivated", "No file changes")


def test_initial_snapshot_describes_project() -> None:
    summary = make_project_summary(tempo=98, tracks=(make_track(),))
    groups = describe_initial_snapshot(summary, file_count=3).groups
    assert [group.title for group in groups] == ["Song", "Tracks", "Samples and files"]
    assert groups[0].lines[0] == "First snapshot: 1 track, 98 BPM, 3 files"


def test_a_sample_the_daw_rendered_itself_is_not_a_new_sample() -> None:
    rendered = "Samples/Processed/Consolidate/take [1].wav"
    older = make_project_summary(samples=("Samples/Recorded/take.wav",))
    newer = make_project_summary(
        samples=("Samples/Recorded/take.wav", rendered), rendered_samples=(rendered,)
    )
    assert summarize_changes(older, newer, FileChanges()).lines == ("No file changes",)


def test_only_the_set_saved_again_is_one_line() -> None:
    summary = make_project_summary(tempo=120)
    changes = FileChanges(modified=("Song.als",))
    assert summarize_changes(summary, summary, changes, main_set_path="Song.als").lines == (
        "Set saved again, but nothing the app tracks changed",
    )


def test_saved_again_with_another_file_changed_lists_the_files() -> None:
    summary = make_project_summary(tempo=120)
    changes = FileChanges(modified=("Song.als", "Samples/kick.wav"))
    assert summarize_changes(summary, summary, changes, main_set_path="Song.als").lines == (
        "Files: 2 modified",
    )


def test_collected_samples_are_one_line() -> None:
    older = make_project_summary(samples=("D:/Library/snare.wav",))
    newer = make_project_summary(samples=("Samples/Imported/snare.wav",))
    collected = {"D:/Library/snare.wav": "Samples/Imported/snare.wav"}
    lines = summarize_changes(older, newer, FileChanges(), collected_samples=collected).lines
    assert lines == ("1 sample collected into the project", "No file changes")
