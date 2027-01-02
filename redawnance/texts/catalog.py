"""All the text areas together: what `texts()` returns."""

from dataclasses import dataclass, field

from redawnance.texts.app_texts import AppTexts
from redawnance.texts.file_texts import FileTexts
from redawnance.texts.history_format_texts import HistoryFormatTexts
from redawnance.texts.history_texts import HistoryTexts
from redawnance.texts.preview_texts import PreviewTexts
from redawnance.texts.problem_report_texts import ProblemReportTexts
from redawnance.texts.project_texts import ProjectTexts
from redawnance.texts.restore_texts import RestoreTexts
from redawnance.texts.tour_texts import TourTexts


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
    tour: TourTexts = field(default_factory=TourTexts)
