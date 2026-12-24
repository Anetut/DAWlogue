"""All the text areas together: what `texts()` returns."""

from dataclasses import dataclass, field

from dawlogue.texts.app_texts import AppTexts
from dawlogue.texts.file_texts import FileTexts
from dawlogue.texts.history_format_texts import HistoryFormatTexts
from dawlogue.texts.history_texts import HistoryTexts
from dawlogue.texts.preview_texts import PreviewTexts
from dawlogue.texts.problem_report_texts import ProblemReportTexts
from dawlogue.texts.project_texts import ProjectTexts
from dawlogue.texts.restore_texts import RestoreTexts


@dataclass(frozen=True, slots=True)
class Texts:
    app: AppTexts = field(default_factory=AppTexts)
    project: ProjectTexts = field(default_factory=ProjectTexts)
    history: HistoryTexts = field(default_factory=HistoryTexts)
    restore: RestoreTexts = field(default_factory=RestoreTexts)
    files: FileTexts = field(default_factory=FileTexts)
    previews: PreviewTexts = field(default_factory=PreviewTexts)
    problem_report: ProblemReportTexts = field(default_factory=ProblemReportTexts)
    history_format: HistoryFormatTexts = field(default_factory=HistoryFormatTexts)
