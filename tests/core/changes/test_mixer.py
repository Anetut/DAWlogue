from redawnance.core.changes.mixer import describe_mixer_changes
from redawnance.core.models.project_summary import MixerSummary
from tests.builders.summaries import make_track

HALF_GAIN = 0.501187  # -6.0 dB


def mixer_lines(
    old: MixerSummary, new: MixerSummary, return_labels: tuple[str, ...] = ()
) -> list[str]:
    return describe_mixer_changes(make_track(mixer=old), make_track(mixer=new), return_labels)


def test_reports_volume_pan_and_sends_as_live_shows_them() -> None:
    old = MixerSummary(volume=1.0, pan=0.0, sends=(0.0, 1.0))
    new = MixerSummary(volume=HALF_GAIN, pan=-0.5, sends=(1.0, 1.0))
    assert mixer_lines(old, new) == [
        "Volume 0.0 → -6.0 dB",
        "Pan C → 25L",
        "Send A -inf → 0.0 dB",
    ]


def test_sends_are_named_after_their_return_track() -> None:
    old = MixerSummary(sends=(0.0, 0.0))
    new = MixerSummary(sends=(1.0, 1.0))
    assert mixer_lines(old, new, ("'A-Reverb'", "'Big Hall'")) == [
        "Send to 'A-Reverb' -inf → 0.0 dB",
        "Send to 'Big Hall' -inf → 0.0 dB",
    ]


def test_a_send_without_a_known_return_track_keeps_lives_knob_name() -> None:
    old = MixerSummary(sends=(0.0, 0.0))
    new = MixerSummary(sends=(0.0, 1.0))
    assert mixer_lines(old, new, ("'A-Reverb'",)) == ["Send B -inf → 0.0 dB"]


def test_differences_too_small_to_see_are_not_reported() -> None:
    assert mixer_lines(MixerSummary(volume=1.0), MixerSummary(volume=1.0001)) == []


def test_automated_settings_are_left_to_the_automation_line() -> None:
    assert mixer_lines(MixerSummary(volume=1.0), MixerSummary(volume=None)) == []
