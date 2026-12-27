"""Methods callable from TypeScript as `window.pywebview.api.<method_name>(...)`.

Each method calls one use case from services/ and turns the result into a payload (serializers.py):
no decisions are made here. Raising a DawlogueError rejects the JavaScript promise with the
error's message. Every call runs under one lock and is logged (frontend_call.py), apart from
following a search for projects, which only reads folder names (project_search_calls.py).

The calls are grouped by what they are about, one module each; this class puts them together into
the one object pywebview exposes.
"""

from dawlogue.api.discard_calls import DiscardCalls
from dawlogue.api.export_calls import ExportCalls
from dawlogue.api.history_calls import HistoryCalls
from dawlogue.api.preference_calls import PreferenceCalls
from dawlogue.api.problem_report_calls import ProblemReportCalls
from dawlogue.api.project_calls import ProjectCalls
from dawlogue.api.project_search_calls import ProjectSearchCalls


class FrontendApi(
    ProjectCalls,
    PreferenceCalls,
    HistoryCalls,
    ProblemReportCalls,
    ProjectSearchCalls,
    ExportCalls,
    DiscardCalls,
):
    """Facade exposing the application's use cases to the web frontend."""
