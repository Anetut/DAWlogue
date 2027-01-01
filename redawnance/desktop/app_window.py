"""Assemble the application (session, preview server, API, dialogs, DAW programs, tray) and run
the window."""

import logging
from pathlib import Path

import webview

from redawnance.api.frontend_api import FrontendApi
from redawnance.app_data_folder import app_data_folder
from redawnance.constants import APP_NAME
from redawnance.desktop.app_logging import configure_logging, default_log_folder, log_startup
from redawnance.desktop.background_running import BackgroundRunning
from redawnance.desktop.background_save_checks import (
    SAVE_KEPT_EVENT_SCRIPT,
    BackgroundSaveChecks,
    export_found_event_script,
    project_opened_event_script,
)
from redawnance.desktop.daw_programs import SystemDawPrograms
from redawnance.desktop.desktop_windows import DesktopWindowReader, create_desktop_windows
from redawnance.desktop.downloads_folder import problem_report_folder
from redawnance.desktop.frontend_location import resolve_frontend_url
from redawnance.desktop.log_folder import FileManagerLogFolder
from redawnance.desktop.login_start import SystemLoginStart
from redawnance.desktop.native_dialogs import PywebviewDialogs
from redawnance.desktop.preview_media_server import PreviewMediaServer
from redawnance.desktop.single_instance import SingleInstance
from redawnance.desktop.system_shell import DesktopShell
from redawnance.desktop.unsaved_set_reminders import UnsavedSetReminders
from redawnance.desktop.window_icon import use_own_taskbar_entry, window_icon_path
from redawnance.services.daw.unsaved_set_check import UnsavedSetCheck
from redawnance.services.exports.previews import get_preview_file
from redawnance.services.project.app_session import AppSession

INITIAL_WINDOW_WIDTH = 1200
INITIAL_WINDOW_HEIGHT = 760
MINIMUM_WINDOW_SIZE = (800, 500)

_logger = logging.getLogger(__name__)


def run_app(use_dev_server: bool = False, minimized: bool = False) -> None:
    """Open the app window and block until ReDAWnance quits. `minimized`: started at login, it
    waits in the tray (or the taskbar, the Dock) instead of popping up. When ReDAWnance already
    runs, that one shows its window instead, and this one ends at once."""
    log_folder = default_log_folder()
    configure_logging(log_folder)
    log_startup()
    single_instance = SingleInstance(app_data_folder())
    if not single_instance.claim():
        if minimized or single_instance.ask_running_one_to_show():
            return
        _logger.warning("ReDAWnance seems to run already but does not answer: starting anyway")
    try:
        use_own_taskbar_entry()
        session = AppSession.create_default()
        background = BackgroundRunning(
            session.has_shown_background_notice,
            session.remember_background_notice_shown,
            lambda: session.preferences().keeps_running_when_closed,
        )
        try:
            _run_window(session, background, single_instance, log_folder, use_dev_server, minimized)
        finally:
            background.stop()
    finally:
        single_instance.release()


def _run_window(
    session: AppSession,
    background: BackgroundRunning,
    single_instance: SingleInstance,
    log_folder: Path,
    use_dev_server: bool,
    minimized: bool,
) -> None:
    is_in_tray = background.start_tray()
    dialogs = PywebviewDialogs()
    previews = PreviewMediaServer(
        lambda snapshot_id: get_preview_file(session.repository, snapshot_id)
    )
    # Read for the unsaved-changes reminders and for exports; None where it can't be seen.
    desktop = create_desktop_windows()
    unsaved_set_reminders = _create_unsaved_set_reminders(session, background, desktop)
    api = FrontendApi(
        session,
        dialogs,
        SystemDawPrograms(),
        previews,
        FileManagerLogFolder(log_folder),
        DesktopShell(),
        problem_report_folder(),
        login_start=SystemLoginStart(),
        background_running=background,
        unsaved_set_watching=unsaved_set_reminders,
    )
    window = webview.create_window(
        APP_NAME,
        url=resolve_frontend_url(use_dev_server),
        js_api=api,
        width=INITIAL_WINDOW_WIDTH,
        height=INITIAL_WINDOW_HEIGHT,
        min_size=MINIMUM_WINDOW_SIZE,
        background_color="#1e1f22",
        hidden=minimized and is_in_tray,
        minimized=minimized and not is_in_tray,
    )
    if window is None:
        raise RuntimeError("pywebview could not create the application window.")
    dialogs.attach_window(window)
    background.attach_window(window)
    window.events.closing += background.stays_open_on_close
    single_instance.listen(background.show_window)
    save_checks = BackgroundSaveChecks(
        api.keep_new_save,
        lambda: window.evaluate_js(SAVE_KEPT_EVENT_SCRIPT),
        find_opened_project=api.find_project_opened_in_daw,
        on_project_opened=lambda opened: window.evaluate_js(project_opened_event_script(opened)),
        find_new_export=lambda: api.keep_new_export(desktop.read() if desktop else None),
        on_export_found=lambda notice: window.evaluate_js(export_found_event_script(notice)),
    )
    previews.start()
    save_checks.start()
    if unsaved_set_reminders is not None:
        unsaved_set_reminders.start()
    try:
        webview.start(debug=use_dev_server, icon=str(window_icon_path()))
    finally:
        if unsaved_set_reminders is not None:
            unsaved_set_reminders.stop()
        save_checks.stop()
        previews.stop()
        session.shut_down()


def _create_unsaved_set_reminders(
    session: AppSession, background: BackgroundRunning, desktop: DesktopWindowReader | None
) -> UnsavedSetReminders | None:
    """None where ReDAWnance can't see the DAW's window (desktop_windows.py)."""
    if desktop is None:
        return None
    return UnsavedSetReminders(UnsavedSetCheck(session), desktop, background.notify)
