"""Create the main application window and run the GUI loop."""

import webview

from ableton_vcs.api.frontend_api import FrontendApi
from ableton_vcs.constants import APP_NAME
from ableton_vcs.desktop.frontend_location import resolve_frontend_url

INITIAL_WINDOW_WIDTH = 1200
INITIAL_WINDOW_HEIGHT = 760
MINIMUM_WINDOW_SIZE = (800, 500)


def run_app(use_dev_server: bool = False) -> None:
    """Open the app window and block until it is closed."""
    webview.create_window(
        APP_NAME,
        url=resolve_frontend_url(use_dev_server),
        js_api=FrontendApi(),
        width=INITIAL_WINDOW_WIDTH,
        height=INITIAL_WINDOW_HEIGHT,
        min_size=MINIMUM_WINDOW_SIZE,
    )
    webview.start(debug=use_dev_server)
