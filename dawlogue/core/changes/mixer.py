"""Describe mixer changes on one track: volume, pan and sends, as Live displays them.

A send is named after the return track it feeds ("send to 'A-Reverb'"), because people rename
their returns and "Send A" alone does not say where the sound goes.
"""

from collections.abc import Callable

from dawlogue.core.changes.wording import format_decibels, format_pan
from dawlogue.core.models.project_summary import TrackSummary


def describe_mixer_changes(
    old: TrackSummary, new: TrackSummary, track_label: str, return_labels: tuple[str, ...] = ()
) -> list[str]:
    """`return_labels` name the return tracks in send order: "'A-Reverb'", "'B-Delay'".

    Automated settings (None) are skipped: the automation line describes those.
    """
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
            lines.append(f"{track_label}: {_name_send(index, return_labels)} {send} dB")
    return lines


def _name_send(index: int, return_labels: tuple[str, ...]) -> str:
    """ "send to 'A-Reverb'", or Live's knob name "Send A" when the return track is unknown."""
    if index < len(return_labels):
        return f"send to {return_labels[index]}"
    return f"Send {chr(ord('A') + index)}"


def _describe_change(
    old_value: float | None, new_value: float | None, format_value: Callable[[float], str]
) -> str | None:
    """ "-3.0 → -6.0", or None when either is unknown or the difference does not show on screen."""
    if old_value is None or new_value is None:
        return None
    old_text, new_text = format_value(old_value), format_value(new_value)
    return f"{old_text} → {new_text}" if old_text != new_text else None
