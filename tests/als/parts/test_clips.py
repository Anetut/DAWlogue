import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.parts.clips import summarize_arrangement_clips
from ableton_vcs.core.models.project_summary import ClipSummary
from tests.builders.als_files import (
    make_arrangement_audio_clip_xml,
    make_midi_clip_xml,
    make_sample_clip_xml,
    make_track_xml,
)


def read_clips(arrangement_clips_xml: str, session_clips_xml: str = "") -> list[ClipSummary]:
    track_xml = make_track_xml(
        "AudioTrack",
        1,
        "Vox",
        clips_xml=session_clips_xml,
        arrangement_clips_xml=arrangement_clips_xml,
    )
    return summarize_arrangement_clips(ElementTree.fromstring(track_xml))


def test_reads_position_gain_and_transpose_in_song_order() -> None:
    clips_xml = make_arrangement_audio_clip_xml(16, 32) + make_arrangement_audio_clip_xml(
        0, 8, gain=0.5, semitones=-2, cents=50
    )
    first, second = read_clips(clips_xml)
    assert (first.start_beat, first.end_beat, first.gain, first.transpose) == (0, 8, 0.5, -1.5)
    assert (second.start_beat, second.end_beat) == (16, 32)


def test_midi_clips_have_position_only() -> None:
    [clip] = read_clips(make_midi_clip_xml(notes=(), start=4, end=8))
    assert clip == ClipSummary(start_beat=4, end_beat=8)


def test_session_clips_are_not_in_the_arrangement() -> None:
    assert read_clips("", session_clips_xml=make_sample_clip_xml("a.wav")) == []


def warp_fingerprint(warp_beats: tuple[float, ...], clip_id: int = 0) -> str | None:
    [clip] = read_clips(
        make_arrangement_audio_clip_xml(0, 8, warp_beats=warp_beats, clip_id=clip_id)
    )
    return clip.warp_fingerprint


def test_warp_fingerprint_changes_when_a_marker_moves_but_not_with_ids() -> None:
    assert warp_fingerprint((0, 4)) != warp_fingerprint((0, 5))
    assert warp_fingerprint((0, 4), clip_id=0) == warp_fingerprint((0, 4), clip_id=7)
