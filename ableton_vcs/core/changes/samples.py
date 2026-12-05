"""Describe which samples the set uses: new ones, dropped ones and ones collected into the project.

Samples rendered by Consolidate are the new clips' audio, already described with the clips, so
they are not counted as new samples here.
"""

from collections.abc import Mapping

from ableton_vcs.core.changes.consolidation import is_consolidated_sample
from ableton_vcs.core.changes.wording import count
from ableton_vcs.core.models.project_summary import ProjectSummary


def describe_sample_changes(
    older: ProjectSummary, newer: ProjectSummary, collected_samples: Mapping[str, str]
) -> list[str]:
    """`collected_samples` maps outside samples to their identical copies inside the project."""
    added_count = sum(
        1
        for path in set(newer.sample_paths) - set(older.sample_paths)
        if not is_consolidated_sample(path) and path not in collected_samples.values()
    )
    removed_count = len(set(older.sample_paths) - set(newer.sample_paths) - set(collected_samples))
    lines = []
    if collected_samples:
        lines.append(f"{count(len(collected_samples), 'sample')} collected into the project")
    if added_count:
        lines.append(f"{count(added_count, 'new sample')} used")
    if removed_count:
        lines.append(f"{count(removed_count, 'sample')} no longer used")
    return lines
