"""Assemble the application (session, preview server, API, dialogs, DAW programs) and run the
window."""

import webview

from dawlogue.api.frontend_api import FrontendApi
from dawlogue.constants import APP_NAME
from dawlogue.desktop.app_logging import configure_logging, default_log_folder, log_startup
from dawlogue.desktop.background_save_checks import (
    SAVE_KEPT_EVENT_SCRIPT,
    BackgroundSaveChecks,
    project_opened_event_script,
)
from dawlogue.desktop.daw_programs import SystemDawPrograms
from dawlogue.desktop.downloads_folder import problem_report_folder
from dawlogue.desktop.frontend_location import resolve_frontend_url
from dawlogue.desktop.log_folder import FileManagerLogFolder
from dawlogue.desktop.native_dialogs import PywebviewDialogs
from dawlogue.desktop.preview_media_server import PreviewMediaServer
from dawlogue.desktop.system_shell import DesktopShell
from dawlogue.desktop.window_icon import use_own_taskbar_entry, window_icon_path
from dawlogue.services.app_session import AppSession
from dawlogue.services.preview_service import get_preview_file

INITIAL_WINDOW_WIDTH = 1200
INITIAL_WINDOW_HEIGHT = 760
MINIMUM_WINDOW_SIZE = (800, 500)


def run_app(use_dev_server: bool = False) -> None:
    """Open the app window and block until it is closed."""
    log_folder = default_log_folder()
    configure_logging(log_folder)
    log_startup()
    use_own_taskbar_entry()
    session = AppSession.create_default()
    dialogs = PywebviewDialogs()
    previews = PreviewMediaServer(
        lambda snapshot_id: get_preview_file(session.repository, snapshot_id)
    )
    api = FrontendApi(
        session,
        dialogs,
        SystemDawPrograms(),
        previews,
        FileManagerLogFolder(log_folder),
        DesktopShell(),
        problem_report_folder(),
    )
    window = webview.create_window(
        APP_NAME,
        url=resolve_frontend_url(use_dev_server),
        js_api=api,
        width=INITIAL_WINDOW_WIDTH,
        height=INITIAL_WINDOW_HEIGHT,
        min_size=MINIMUM_WINDOW_SIZE,
        background_color="#1e1f22",
    )
    if window is None:
        raise RuntimeError("pywebview could not create the application window.")
    dialogs.attach_window(window)
    save_checks = BackgroundSaveChecks(
        api.keep_new_save,
        lambda: window.evaluate_js(SAVE_KEPT_EVENT_SCRIPT),
        find_opened_project=api.find_project_opened_in_daw,
        on_project_opened=lambda opened: window.evaluate_js(project_opened_event_script(opened)),
    )
    previews.start()
    save_checks.start()
    try:
        webview.start(debug=use_dev_server, icon=str(window_icon_path()))
    finally:
        save_checks.stop()
        previews.stop()
        session.shut_down()
