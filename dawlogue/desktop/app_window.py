"""Assemble the application (session, preview server, API, dialogs, Ableton) and run the window."""

import logging

import webview

from dawlogue.api.frontend_api import FrontendApi
from dawlogue.app_data_folder import adopt_folder_from_before_rename, app_data_folder
from dawlogue.constants import APP_NAME
from dawlogue.desktop.ableton_app import AbletonLiveApp
from dawlogue.desktop.app_logging import configure_logging, default_log_folder, log_startup
from dawlogue.desktop.frontend_location import resolve_frontend_url
from dawlogue.desktop.log_folder import FileManagerLogFolder
from dawlogue.desktop.native_dialogs import PywebviewDialogs
from dawlogue.desktop.preview_media_server import PreviewMediaServer
from dawlogue.desktop.window_icon import use_own_taskbar_entry, window_icon_path
from dawlogue.services.app_session import AppSession
from dawlogue.services.preview_service import get_preview_file

INITIAL_WINDOW_WIDTH = 1200
INITIAL_WINDOW_HEIGHT = 760
MINIMUM_WINDOW_SIZE = (800, 500)

_logger = logging.getLogger(__name__)


def run_app(use_dev_server: bool = False) -> None:
    """Open the app window and block until it is closed."""
    old_folder = adopt_folder_from_before_rename(app_data_folder())
    log_folder = default_log_folder()
    configure_logging(log_folder)
    log_startup()
    use_own_taskbar_entry()
    if old_folder:
        _logger.info("Moved the settings and logs from %s", old_folder)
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
        webview.start(debug=use_dev_server, icon=str(window_icon_path()))
    finally:
        previews.stop()
