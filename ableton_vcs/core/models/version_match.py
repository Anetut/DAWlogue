"""An earlier version the working project turns out to match again."""

from dataclasses import dataclass

from ableton_vcs.core.models.snapshot import Snapshot


@dataclass(frozen=True, slots=True)
class VersionMatch:
    snapshot: Snapshot
    # True: every file is identical. False: only the music matches (tempo, tracks, devices,
    # notes, mixer, automation, locators, samples); Live may still have saved other details.
    is_exact: bool
