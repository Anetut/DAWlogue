"""Build ProjectSummary and TrackSummary values for change-summary tests."""

from dataclasses import replace
from typing import Any

from redawnance.core.models.project_summary import (
    LocatorSummary,
    ProjectSummary,
    TrackKind,
    TrackSummary,
)


def make_project_summary(
    tempo: float = 120,
    tracks: tuple[TrackSummary, ...] = (),
    samples: tuple[str, ...] = (),
    locators: tuple[LocatorSummary, ...] = (),
    time_signature: str = "4/4",
    rendered_samples: tuple[str, ...] = (),
) -> ProjectSummary:
    return ProjectSummary(
        saved_with="12.1",
        tempo_bpm=tempo,
        time_signature=time_signature,
        tracks=tracks,
        sample_paths=samples,
        locators=locators,
        rendered_sample_paths=rendered_samples,
    )


def make_track(
    track_id: str = "1", name: str = "Vox", kind: TrackKind = TrackKind.AUDIO, **fields: Any
) -> TrackSummary:
    """A track with any TrackSummary field overridden by keyword: make_track(clip_count=3)."""
    return replace(TrackSummary(track_id, name, kind), **fields)
