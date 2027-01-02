"""What every part of the frontend API shares: the session, the desktop's tools and the lock."""

import logging
import threading
from pathlib import Path

from redawnance.api.payloads.project import ProjectPayload
from redawnance.api.ports import (
    BackgroundRunning,
    DawPrograms,
    LogFolder,
    LoginStart,
    NativeDialogs,
    PreviewServer,
    SystemShell,
    UnsavedSetWatching,
)
from redawnance.api.serializers.project import serialize_project
from redawnance.errors import RedawnanceError
from redawnance.services.daw.auto_save import SaveWatcher
from redawnance.services.daw.follow import DawFollower
from redawnance.services.daw.set_read_ahead import SetReadAhead
from redawnance.services.exports.folder import export_folder_of
from redawnance.services.exports.watch import ExportWatcher
from redawnance.services.history.starting_point import start_history
from redawnance.services.project.app_session import AppSession
from redawnance.services.project.project_repository import ProjectRepository
from redawnance.services.project.project_search import ProjectSearch
from redawnance.services.project.working_status import get_working_status

_logger = logging.getLogger(__name__)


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
        set_read_ahead: SetReadAhead | None = None,
        project_search: ProjectSearch | None = None,
        home_folder: Path | None = None,
    ) -> None:
        self._session = session
        self._dialogs = dialogs
        self._daw_programs = daw_programs
        self._previews = previews
        self._log_folder = log_folder
        self._shell = shell
        self._report_folder = report_folder  # where problem reports are saved, e.g. Downloads
        self._lock = threading.RLock()
        # A background call's last failure (frontend_call.py), so it is logged once, not each time.
        self._last_quiet_failures: dict[str, str] = {}
        self._save_watcher = SaveWatcher()
        self._export_watcher = ExportWatcher()
        self._daw_follower = daw_follower or DawFollower.for_supported_daws()
        self._login_start = login_start  # None: starting at login is not offered
        self._background_running = background_running  # None: closing quits, not offered
        self._unsaved_set_watching = unsaved_set_watching  # None: not offered
        self._set_read_ahead = set_read_ahead or SetReadAhead()
        self._project_search = project_search or ProjectSearch()
        self._home_folder = home_folder or Path.home()  # where Find projects suggests looking

    def _read_sets_ahead(self) -> None:
        """Before the lock (frontend_call.py): read the set a call is about to need, so the
        window's other calls don't wait meanwhile. Only reads; on any trouble the call itself
        reads the set, as before."""
        try:
            if self._session.has_open_project:
                self._set_read_ahead.read_ahead(self._session.repository)
        except RedawnanceError:
            return  # expected (the project folder moved away…): the call itself says so, once
        except Exception:  # never in the way of the call itself
            _logger.warning("Reading the set ahead failed", exc_info=True)

    def _project_payload(self) -> ProjectPayload:
        repository = self._session.repository
        return serialize_project(repository, get_working_status(repository), self._previews)

    def _start_watching(self, repository: ProjectRepository) -> None:
        """A project just opened: its history starts if it has none, and from now on each save in
        the DAW counts (auto_save.py), and so does each mix exported into it (watch.py)."""
        start_history(repository)
        self._save_watcher.watch(repository)
        self._export_watcher.watch(
            repository, export_folder_of(repository, self._session.preferences())
        )
