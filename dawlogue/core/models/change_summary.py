"""What changed between two versions of a project, as short human-readable sentences."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ChangeSummary:
    """Ordered list of short sentences, most important first."""

    lines: tuple[str, ...]
