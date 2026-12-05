"""Describe song-wide changes: tempo and time signature."""

from ableton_vcs.core.models.project_summary import ProjectSummary


def describe_tempo_change(older: ProjectSummary, newer: ProjectSummary) -> list[str]:
    if older.tempo_bpm is None or newer.tempo_bpm is None or older.tempo_bpm == newer.tempo_bpm:
        return []
    return [f"Tempo {format_bpm(older.tempo_bpm)} → {format_bpm(newer.tempo_bpm)} BPM"]


def describe_time_signature_change(older: ProjectSummary, newer: ProjectSummary) -> list[str]:
    if not older.time_signature or not newer.time_signature:
        return []
    if older.time_signature == newer.time_signature:
        return []
    return [f"Time signature {older.time_signature} → {newer.time_signature}"]


def format_bpm(bpm: float) -> str:
    """120.0 → "120", 92.5 → "92.5"."""
    return f"{bpm:g}"
