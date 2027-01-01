"""Reporting a problem: the report's details and the saved file.

Mirrored in frontend/src/app/backend/<area>/models/. Keys are camelCase: the
JavaScript wire format.
"""

from typing import TypedDict


class ProblemReportInfoPayload(TypedDict):
    emailAddress: str
    setup: str  # app version, system, what the set was saved with: added to every report


class PreparedReportPayload(TypedDict):
    fileName: str
    sizeBytes: int
    isTooBigForEmail: bool
