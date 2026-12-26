"""What every part of the frontend API shares: the session, the desktop's tools and the lock."""

import threading
from pathlib import Path

from dawlogue.api.payloads import ProjectPayload
from dawlogue.api.ports import (
    BackgroundRunning,
    DawPrograms,
    LogFolder,
    LoginStart,
    NativeDialogs,
    PreviewServer,
    SystemShell,
    UnsavedSetWatching,
)
from dawlogue.api.serializers import serialize_project
from dawlogue.services.app_session import AppSession
from dawlogue.services.auto_save import SaveWatcher
from dawlogue.services.daw_follow import DawFollower
from dawlogue.services.working_status import get_working_status


class FrontendApiBase:
    """The dependencies; the calls themselves are in project_calls, history_calls and
    problem_report_calls, which FrontendApi puts together."""

    def __init__(
        self,
        session: AppSession,
        dialogs: NativeDialogs,
        daw_programs: DawPrograms,
        previews: PreviewServer,
        log_folder: LogFolder | None = None,
        shell: SystemShell | None = None,
        report_folder: Path | None = None,
        daw_follower: DawFollower | None = None,
        login_start: LoginStart | None = None,
        background_running: BackgroundRunning | None = None,
        unsaved_set_watching: UnsavedSetWatching | None = None,
    ) -> None:
        self._session = session
        self._dialogs = dialogs
        self._daw_programs = daw_programs
        self._previews = previews
        self._log_folder = log_folder
        self._shell = shell
        self._report_folder = report_folder  # where problem reports are saved, e.g. Downloads
        self._lock = threading.RLock()
        self._save_watcher = SaveWatcher()
        self._daw_follower = daw_follower or DawFollower.for_supported_daws()
        self._login_start = login_start  # None: starting at login is not offered
        self._background_running = background_running  # None: closing quits, not offered
        self._unsaved_set_watching = unsaved_set_watching  # None: not offered

    def _project_payload(self) -> ProjectPayload:
        repository = self._session.repository
        return serialize_project(repository, get_working_status(repository), self._previews)
