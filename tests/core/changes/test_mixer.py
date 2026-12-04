from ableton_vcs.core.changes.mixer import describe_mixer_changes
from ableton_vcs.core.models.project_summary import MixerSummary
from tests.builders.summaries import make_track

HALF_GAIN = 0.501187  # -6.0 dB


def mixer_lines(old: MixerSummary, new: MixerSummary) -> list[str]:
    return describe_mixer_changes(make_track(mixer=old), make_track(mixer=new), "'Vox'")


def test_reports_volume_pan_and_sends_as_live_shows_them() -> None:
    old = MixerSummary(volume=1.0, pan=0.0, sends=(0.0, 1.0))
    new = MixerSummary(volume=HALF_GAIN, pan=-0.5, sends=(1.0, 1.0))
    assert mixer_lines(old, new) == [
        "'Vox': volume 0.0 → -6.0 dB",
        "'Vox': pan C → 25L",
        "'Vox': Send A -inf → 0.0 dB",
    ]


def test_differences_too_small_to_see_are_not_reported() -> None:
    assert mixer_lines(MixerSummary(volume=1.0), MixerSummary(volume=1.0001)) == []


def test_automated_settings_are_left_to_the_automation_line() -> None:
    assert mixer_lines(MixerSummary(volume=1.0), MixerSummary(volume=None)) == []
