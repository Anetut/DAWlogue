from dawlogue.core.changes.clips import describe_clip_changes
from dawlogue.core.models.project_summary import ClipSummary
from tests.builders.summaries import make_track

INTRO = ClipSummary(start_beat=0, end_beat=16, gain=1.0, transpose=0.0, warp_fingerprint="w1")
VERSE = ClipSummary(start_beat=16, end_beat=48, gain=1.0, transpose=0.0, warp_fingerprint="w2")


def clip_lines(old: tuple[ClipSummary, ...], new: tuple[ClipSummary, ...]) -> list[str]:
    return describe_clip_changes(
        make_track(clip_count=len(old), arrangement_clips=old),
        make_track(clip_count=len(new), arrangement_clips=new),
        "'Vox'",
        (),
    )


def test_reports_clip_count_and_deactivated_clips() -> None:
    old, new = make_track(clip_count=5), make_track(clip_count=6, deactivated_clip_count=2)
    assert describe_clip_changes(old, new, "'Vox'", ()) == [
        "'Vox': clips 5 → 6",
        "'Vox': deactivated clips 0 → 2",
    ]


def test_reports_moved_clips() -> None:
    moved_verse = ClipSummary(32, 64, gain=1.0, transpose=0.0, warp_fingerprint="w2")
    assert clip_lines((INTRO, VERSE), (INTRO, moved_verse)) == ["'Vox': 1 clip moved or resized"]


def test_an_added_clip_is_not_a_moved_clip() -> None:
    outro = ClipSummary(48, 64, gain=0.5, transpose=0.0, warp_fingerprint="w3")
    assert clip_lines((INTRO,), (INTRO, outro)) == ["'Vox': clips 1 → 2"]


def test_reports_gain_transpose_and_warp_edits() -> None:
    edited_intro = ClipSummary(0, 16, gain=0.5, transpose=-2.0, warp_fingerprint="w9")
    assert clip_lines((INTRO, VERSE), (edited_intro, VERSE)) == [
        "'Vox': gain changed on 1 clip",
        "'Vox': transpose changed on 1 clip",
        "'Vox': warp markers changed on 1 clip",
    ]


def test_reports_notes_added_and_removed() -> None:
    old, new = make_track(notes=("c4", "e4", "g4")), make_track(notes=("c4", "e4", "a4", "b4"))
    assert describe_clip_changes(old, new, "'Vox'", ()) == ["'Vox': notes 2 added, 1 removed"]


def test_repeated_notes_are_counted_each_time() -> None:
    old, new = make_track(notes=("c4",)), make_track(notes=("c4", "c4"))
    assert describe_clip_changes(old, new, "'Vox'", ()) == ["'Vox': notes 1 added"]
