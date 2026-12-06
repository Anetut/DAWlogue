"""Assemble the application (session, preview server, API, dialogs, Ableton) and run the window."""

import webview

from ableton_vcs.api.frontend_api import FrontendApi
from ableton_vcs.constants import APP_NAME
from ableton_vcs.desktop.ableton_app import AbletonLiveApp
from ableton_vcs.desktop.app_logging import configure_logging, default_log_folder, log_startup
from ableton_vcs.desktop.frontend_location import resolve_frontend_url
from ableton_vcs.desktop.log_folder import FileManagerLogFolder
from ableton_vcs.desktop.native_dialogs import PywebviewDialogs
from ableton_vcs.desktop.preview_media_server import PreviewMediaServer
from ableton_vcs.services.app_session import AppSession
from ableton_vcs.services.preview_service import get_preview_file

INITIAL_WINDOW_WIDTH = 1200
INITIAL_WINDOW_HEIGHT = 760
MINIMUM_WINDOW_SIZE = (800, 500)


def run_app(use_dev_server: bool = False) -> None:
    """Open the app window and block until it is closed."""
    log_folder = default_log_folder()
    configure_logging(log_folder)
    log_startup()
    session = AppSession.create_default()
    dialogs = PywebviewDialogs()
    previews = PreviewMediaServer(
        lambda snapshot_id: get_preview_file(session.repository, snapshot_id)
    )
    window = webview.create_window(
        APP_NAME,
        url=resolve_frontend_url(use_dev_server),
        js_api=FrontendApi(
            session, dialogs, AbletonLiveApp(), previews, FileManagerLogFolder(log_folder)
        ),
        width=INITIAL_WINDOW_WIDTH,
        height=INITIAL_WINDOW_HEIGHT,
        min_size=MINIMUM_WINDOW_SIZE,
        background_color="#1e1f22",
    )
    if window is None:
        raise RuntimeError("pywebview could not create the application window.")
    dialogs.attach_window(window)
    previews.start()
    try:
        webview.start(debug=use_dev_server)
    finally:
        previews.stop()
