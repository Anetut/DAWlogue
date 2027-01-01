from redawnance.core.models.desktop_windows import DesktopWindows
from redawnance.core.models.export_decision import ExportDecision
from redawnance.services.exports.attach import ExportOutcome, deal_with_export
from redawnance.services.exports.previews import attach_preview
from redawnance.services.exports.watch import FoundExport
from redawnance.services.history.snapshots import create_snapshot
from redawnance.services.project.project_repository import ProjectRepository
from tests.builders.files import write_file
from tests.builders.projects import SongProject


def mix(song_project: SongProject) -> FoundExport:
    return FoundExport(song_project.folder / "Song.wav", is_in_export_folder=False)


def live_showing(title: str) -> DesktopWindows:
    return DesktopWindows(("Explorer", f"{title} - Ableton Live 12 Suite"), None, 0.0)


def test_a_mix_of_the_saved_set_is_attached_to_the_version_the_project_is_on(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    head = create_snapshot(repository, "v1.0", "").snapshot
    write_file(song_project.folder / "Song.wav", b"mix")
    outcome = deal_with_export(repository, mix(song_project), live_showing("Song"))
    assert outcome == ExportOutcome(
        ExportDecision.ATTACH, head.snapshot_id, song_project.folder / "Song.wav", False
    )
    preview = repository.get_snapshot(head.snapshot_id).preview
    assert preview is not None
    assert preview.file_name == "Song.wav"


def test_with_unsaved_changes_in_live_nothing_is_attached_and_the_user_is_asked(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    head = create_snapshot(repository, "v1.0", "").snapshot
    write_file(song_project.folder / "Song.wav", b"mix")
    outcome = deal_with_export(repository, mix(song_project), live_showing("Song*"))
    assert outcome == ExportOutcome(
        ExportDecision.ASK_UNSAVED, head.snapshot_id, song_project.folder / "Song.wav", False
    )
    assert repository.get_snapshot(head.snapshot_id).preview is None


def test_where_windows_can_not_be_seen_the_user_is_asked(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    write_file(song_project.folder / "Song.wav", b"mix")
    outcome = deal_with_export(repository, mix(song_project), None)
    assert outcome is not None
    assert outcome.decision is ExportDecision.ASK_UNKNOWN


def test_another_projects_set_in_live_means_asking(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    create_snapshot(repository, "v1.0", "")
    write_file(song_project.folder / "Song.wav", b"mix")
    outcome = deal_with_export(repository, mix(song_project), live_showing("Other song"))
    assert outcome is not None
    assert outcome.decision is ExportDecision.ASK_UNKNOWN


def test_a_preview_already_attached_is_kept_until_the_user_says(
    song_project: SongProject, repository: ProjectRepository
) -> None:
    head = create_snapshot(repository, "v1.0", "").snapshot
    attach_preview(repository, head.snapshot_id, write_file(song_project.root / "old.wav", b"old"))
    write_file(song_project.folder / "Song.wav", b"mix")
    outcome = deal_with_export(repository, mix(song_project), live_showing("Song"))
    assert outcome is not None
    assert outcome.decision is ExportDecision.ASK_REPLACE
    preview = repository.get_snapshot(head.snapshot_id).preview
    assert preview is not None
    assert preview.file_name == "old.wav"
