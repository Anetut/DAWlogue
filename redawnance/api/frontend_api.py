"""Methods callable from TypeScript as `window.pywebview.api.<method_name>(...)`.

Each method calls one use case from services/ and turns the result into a payload (serializers/):
no decisions are made here. Raising a RedawnanceError rejects the JavaScript promise with the
error's message. Every call runs under one lock and is logged (frontend_call.py), apart from
following a search for projects, which only reads folder names (project_search_calls.py).

The calls are grouped by what they are about, one module each; this class puts them together into
the one object pywebview exposes.
"""

from redawnance.api.app_calls import AppCalls
from redawnance.api.cleanup_calls import CleanupCalls
from redawnance.api.discard_calls import DiscardCalls
from redawnance.api.export_calls import ExportCalls
from redawnance.api.history_calls import HistoryCalls
from redawnance.api.problem_report_calls import ProblemReportCalls
from redawnance.api.project_calls import ProjectCalls
from redawnance.api.project_search_calls import ProjectSearchCalls
from redawnance.api.tour_calls import TourCalls


class FrontendApi(
    ProjectCalls,
    AppCalls,
    HistoryCalls,
    CleanupCalls,
    ProblemReportCalls,
    ProjectSearchCalls,
    ExportCalls,
    DiscardCalls,
    TourCalls,
):
    """Facade exposing the application's use cases to the web frontend."""
