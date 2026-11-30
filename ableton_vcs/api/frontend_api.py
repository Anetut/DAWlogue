"""Methods callable from TypeScript as `window.pywebview.api.<method_name>(...)`.

Every public method returns JSON-serializable data with camelCase keys (the frontend's convention).
Raising an AbletonVcsError rejects the JavaScript promise with the error's message.
pywebview calls these from worker threads, so methods must not touch UI state directly.
"""

from typing import TypedDict

from ableton_vcs import __version__
from ableton_vcs.constants import APP_NAME


class AppInfo(TypedDict):
    name: str
    version: str


class FrontendApi:
    """Facade exposing the application's use cases to the web frontend."""

    def get_app_info(self) -> AppInfo:
        """Return the application name and version shown in the window header."""
        return {"name": APP_NAME, "version": __version__}
