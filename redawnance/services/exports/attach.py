"""What becomes of a mix the user exported into the project folder (core/export_rules.py): attached
to the version the project is on by itself, or a question for the user."""

from dataclasses import dataclass
from pathlib import Path

from redawnance.core.export_rules import decide_export
from redawnance.core.models.desktop_windows import DesktopWindows
from redawnance.core.models.export_decision import ExportDecision
from redawnance.daws.registry import SUPPORTED_DAWS
from redawnance.services.daw.windows import find_daw_window
from redawnance.services.exports.previews import attach_preview
from redawnance.services.exports.watch import FoundExport
from redawnance.services.project.project_repository import ProjectRepository


@dataclass(frozen=True, slots=True)
class ExportOutcome:
    decision: ExportDecision  # never IGNORE
    snapshot_id: str  # the version it was attached to, or would be
    path: Path  # the exported file
    is_in_export_folder: bool  # False: elsewhere in the project folder, part of its history


def deal_with_export(
    repository: ProjectRepository, export: FoundExport, windows: DesktopWindows | None
) -> ExportOutcome | None:
    """`windows`: the desktop's windows, None where they can't be seen. None: nothing to do."""
    head = repository.head_snapshot()
    found = find_daw_window(windows, SUPPORTED_DAWS) if windows is not None else None
    set_names = {
        path.stem
        for path in repository.project_folder.iterdir()
        if path.suffix.lower() == repository.daw.set_file_extension and path.is_file()
    }
    decision = decide_export(
        has_head=head is not None,
        head_has_preview=head is not None and head.preview is not None,
        can_see_daw=windows is not None,
        daw_window=found[1] if found is not None else None,
        project_set_names=set_names,
    )
    if head is None or decision is ExportDecision.IGNORE:
        return None
    if decision is ExportDecision.ATTACH:
        attach_preview(repository, head.snapshot_id, export.path)
    return ExportOutcome(decision, head.snapshot_id, export.path, export.is_in_export_folder)
