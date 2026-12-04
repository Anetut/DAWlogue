"""Describe mixer changes on one track: volume, pan and sends, as Live displays them."""

from collections.abc import Callable

from ableton_vcs.core.changes.wording import format_decibels, format_pan
from ableton_vcs.core.models.project_summary import TrackSummary


def describe_mixer_changes(old: TrackSummary, new: TrackSummary, track_label: str) -> list[str]:
    """Automated settings (None) are skipped: the automation line describes those."""
    lines = []
    volume = _describe_change(old.mixer.volume, new.mixer.volume, format_decibels)
    if volume:
        lines.append(f"{track_label}: volume {volume} dB")
    pan = _describe_change(old.mixer.pan, new.mixer.pan, format_pan)
    if pan:
        lines.append(f"{track_label}: pan {pan}")
    # A return track added or removed changes the number of sends; that is reported as a track.
    sends = zip(old.mixer.sends, new.mixer.sends, strict=False)
    for index, (old_send, new_send) in enumerate(sends):
        send = _describe_change(old_send, new_send, format_decibels)
        if send:
            lines.append(f"{track_label}: Send {chr(ord('A') + index)} {send} dB")
    return lines


def _describe_change(
    old_value: float | None, new_value: float | None, format_value: Callable[[float], str]
) -> str | None:
    """ "-3.0 → -6.0", or None when either is unknown or the difference does not show on screen."""
    if old_value is None or new_value is None:
        return None
    old_text, new_text = format_value(old_value), format_value(new_value)
    return f"{old_text} → {new_text}" if old_text != new_text else None
