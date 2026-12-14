from dawlogue.core.changes.clips import describe_clip_changes
from dawlogue.core.models.project_summary import ClipSummary
from dawlogue.core.note_set_fingerprint import fingerprint_note_set
from tests.builders.summaries import make_track

CONSOLIDATED_SAMPLE = "Samples/Processed/Consolidate/Vox [2026-12-05 101500].wav"


def audio_clip(start: float, end: float, sample: str = "Samples/Recorded/take.wav") -> ClipSummary:
    return ClipSummary(
        start, end, gain=1.0, transpose=0.0, warp_fingerprint=f"w{start}", sample_path=sample
    )


def midi_clip(start: float, end: float, played: list[str], notes: tuple[str, ...]) -> ClipSummary:
    return ClipSummary(
        start, end, notes=notes, played_notes_fingerprint=fingerprint_note_set(played)
    )


def clip_lines(old: tuple[ClipSummary, ...], new: tuple[ClipSummary, ...]) -> list[str]:
    return describe_clip_changes(
        make_track(clip_count=len(old), arrangement_clips=old),
        make_track(clip_count=len(new), arrangement_clips=new),
        "'Vox'",
        rendered_sample_paths={CONSOLIDATED_SAMPLE},
    )


def test_consolidated_audio_clips_are_one_line() -> None:
    old = (audio_clip(0, 4), audio_clip(4, 8), audio_clip(16, 20))
    new = (audio_clip(0, 8, CONSOLIDATED_SAMPLE), audio_clip(16, 20))
    assert clip_lines(old, new) == ["'Vox': 2 clips consolidated into 1"]


def test_merged_audio_without_a_consolidate_sample_is_not_called_consolidated() -> None:
    old = (audio_clip(0, 4), audio_clip(4, 8))
    new = (audio_clip(0, 8, "Samples/Recorded/new take.wav"),)
    assert clip_lines(old, new) == ["'Vox': clips 2 → 1", "'Vox': 1 clip moved or resized"]


def test_consolidated_midi_clips_hide_the_notes_that_only_changed_clip() -> None:
    first = midi_clip(0, 4, played=["c@0"], notes=("c-rel0",))
    second = midi_clip(4, 8, played=["e@4"], notes=("e-rel0",))
    merged = midi_clip(0, 8, played=["c@0", "e@4"], notes=("c-rel0", "e-rel4"))
    assert clip_lines((first, second), (merged,)) == ["'Vox': 2 clips consolidated into 1"]


def test_midi_clips_merged_with_edited_notes_are_not_called_consolidated() -> None:
    first = midi_clip(0, 4, played=["c@0"], notes=("c-rel0",))
    second = midi_clip(4, 8, played=["e@4"], notes=("e-rel0",))
    edited = midi_clip(0, 8, played=["c@0", "g@4"], notes=("c-rel0", "g-rel4"))
    assert "'Vox': 2 clips consolidated into 1" not in clip_lines((first, second), (edited,))


def test_records_from_before_played_notes_existed_are_never_called_consolidated() -> None:
    old = (ClipSummary(0, 4), ClipSummary(4, 8))
    merged = midi_clip(0, 8, played=[], notes=())
    assert "'Vox': 2 clips consolidated into 1" not in clip_lines(old, (merged,))


def test_other_clip_changes_on_the_track_are_still_reported() -> None:
    old = (audio_clip(0, 4), audio_clip(4, 8), audio_clip(16, 20))
    moved = audio_clip(32, 36)
    new = (audio_clip(0, 8, CONSOLIDATED_SAMPLE), moved)
    assert clip_lines(old, new) == [
        "'Vox': 2 clips consolidated into 1",
        "'Vox': 1 clip moved or resized",
        "'Vox': warp markers changed on 1 clip",
    ]
