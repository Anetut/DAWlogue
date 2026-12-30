"""Make a branch the main one: it then runs in the leftmost lane, from the first version on.

Only how the tree is drawn and named changes (state.json); no version is touched, so making the
former main line main again undoes it. The rule itself is in core/main_branch.py.
"""

from redawnance.core.main_branch import plan_main_branch
from redawnance.services.project.project_repository import ProjectRepository


def make_main_branch(repository: ProjectRepository, snapshot_id: str) -> None:
    """`snapshot_id`: any version of the branch to make main."""
    layout = plan_main_branch(repository.history_graph(), repository.state, snapshot_id)
    repository.set_branch_layout(layout.continues_at, layout.branch_names)
