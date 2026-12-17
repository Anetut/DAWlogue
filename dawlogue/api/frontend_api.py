"""Methods callable from TypeScript as `window.pywebview.api.<method_name>(...)`.

Each method calls one use case from services/ and turns the result into a payload (serializers.py):
no decisions are made here. Raising an DawlogueError rejects the JavaScript promise with the
error's message. pywebview calls these from worker threads, so every call runs under one lock: two
operations never touch the history at once.
"""

import functools
import logging
import threading
import time
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Concatenate

from dawlogue import __version__
from dawlogue.api.payloads import (
    AppInfo,
    CleanupPlanPayload,
    CleanupResultPayload,
    CopiedPayload,
    DeletedPayload,
    DeletionPlanPayload,
    ExternalSamplePayload,
    HistoryRemovalPlanPayload,
    LayoutPayload,
    PendingSnapshotPayload,
    PreparedReportPayload,
    ProblemReportInfoPayload,
    ProjectPayload,
    RecentProjectPayload,
    RestoredPayload,
    SnapshotCreatedPayload,
    UnsavedChangesPayload,
    WorkingStatusPayload,
)
from dawlogue.api.ports import DawPrograms, LogFolder, NativeDialogs, PreviewServer, SystemShell
from dawlogue.api.serializers import (
    serialize_cleanup_plan,
    serialize_cleanup_result,
    serialize_copy,
    serialize_deletion,
    serialize_deletion_plan,
    serialize_external_samples,
    serialize_history_removal_plan,
    serialize_project,
    serialize_recent_projects,
    serialize_restore,
    serialize_snapshot_creation,
    serialize_unsaved_changes,
    serialize_working_status,
)
from dawlogue.constants import APP_NAME, PROBLEM_REPORT_EMAIL
from dawlogue.errors import DawlogueError
from dawlogue.services.app_session import AppSession
from dawlogue.services.cleanup_service import clean_up, plan_cleanup
from dawlogue.services.daw_sets import existing_set_path, working_set_path
from dawlogue.services.delete_service import delete_version, plan_deletion
from dawlogue.services.external_samples import list_current_external_samples
from dawlogue.services.history_removal import delete_project_history, plan_history_removal
from dawlogue.services.preview_service import (
    attach_preview,
    get_preview_file,
    remove_preview,
    save_preview_copy,
)
from dawlogue.services.problem_report import (
    EmailService,
    compose_problem_email,
    create_problem_report,
    describe_setup,
)
from dawlogue.services.restore_service import (
    restore_as_named_copy,
    restore_into_working_project,
)
from dawlogue.services.snapshot_service import create_snapshot, suggest_next_label
from dawlogue.services.unsaved_changes import describe_unsaved_changes
from dawlogue.services.working_status import get_working_status

_logger = logging.getLogger(__name__)
_frontend_logger = logging.getLogger("dawlogue.frontend")

# Called every few seconds in the background: logged only when they fail, not to flood the log.
_QUIET_METHODS = frozenset({"get_working_status", "is_daw_running"})
_MAXIMUM_LOGGED_ARGUMENT_LENGTH = 200
_GENERIC_FILE_MANAGER_NAME = "file manager"  # without a shell, as in tests


def _exclusive_frontend_call[**Parameters, Result](
    method: Callable[Concatenate["FrontendApi", Parameters], Result],
) -> Callable[Concatenate["FrontendApi", Parameters], Result]:
    """Serialize calls, log each one, and turn unexpected exceptions into a readable error."""

    @functools.wraps(method)
    def wrapper(
        self: "FrontendApi", /, *args: Parameters.args, **kwargs: Parameters.kwargs
    ) -> Result:
        call = _describe_call(method.__name__, args, kwargs)
        with self._lock:
            started = time.perf_counter()
            try:
                result = method(self, *args, **kwargs)
            except DawlogueError as error:
                _logger.warning("%s failed: %s", call, error)  # shown to the user as is
                raise
            except Exception as error:
                _logger.exception("%s: unexpected error", call)
                raise DawlogueError(f"Something went wrong: {error}") from error
            if method.__name__ not in _QUIET_METHODS:
                _logger.info("%s done in %.2f s", call, time.perf_counter() - started)
            return result

    return wrapper


def _describe_call(name: str, args: tuple[object, ...], kwargs: dict[str, object]) -> str:
    """`create_snapshot('v1.1', 'bass idea')`, long arguments cut short."""
    parts = [repr(argument) for argument in args]
    parts += [f"{key}={value!r}" for key, value in kwargs.items()]
    shortened = [
        part
        if len(part) <= _MAXIMUM_LOGGED_ARGUMENT_LENGTH
        else part[:_MAXIMUM_LOGGED_ARGUMENT_LENGTH] + "…"
        for part in parts
    ]
    return f"{name}({', '.join(shortened)})"


class FrontendApi:
    """Facade exposing the application's use cases to the web frontend."""

    def __init__(
        self,
        session: AppSession,
        dialogs: NativeDialogs,
        daw_programs: DawPrograms,
        previews: PreviewServer,
        log_folder: LogFolder | None = None,
        shell: SystemShell | None = None,
        report_folder: Path | None = None,
    ) -> None:
        self._session = session
        self._dialogs = dialogs
        self._daw_programs = daw_programs
        self._previews = previews
        self._log_folder = log_folder
        self._shell = shell
        self._report_folder = report_folder  # where problem reports are saved, e.g. Downloads
        self._lock = threading.RLock()

    # Project

    def log_frontend_error(self, message: str, details: str = "") -> None:
        """An error in the window's own code, so it ends up in the log file too."""
        _frontend_logger.error("%s%s", message, f"\n{details}" if details else "")

    @_exclusive_frontend_call
    def open_log_folder(self) -> None:
        if self._log_folder is None:
            raise DawlogueError("There is no log folder in this setup.")
        self._log_folder.open()

    def get_app_info(self) -> AppInfo:
        """Return the application name and version shown in the window header."""
        return {
            "name": APP_NAME,
            "version": __version__,
            "fileManagerName": (
                self._shell.file_manager_name if self._shell else _GENERIC_FILE_MANAGER_NAME
            ),
        }

    @_exclusive_frontend_call
    def get_layout(self) -> LayoutPayload:
        """How the window was arranged last time (the details panel open or collapsed)."""
        return {"isDetailsPanelCollapsed": self._session.is_details_panel_collapsed()}

    @_exclusive_frontend_call
    def set_details_panel_collapsed(self, is_collapsed: bool) -> None:
        self._session.set_details_panel_collapsed(is_collapsed)

    @_exclusive_frontend_call
    def reopen_last_project(self) -> ProjectPayload | None:
        return self._project_payload() if self._session.reopen_last_project() else None

    @_exclusive_frontend_call
    def choose_project_folder(self) -> str | None:
        """The folder picked in the folder dialog, or None when cancelled. Opening it is a separate
        call, so the window can say it is opening while the files are read the first time."""
        folder = self._dialogs.choose_folder()
        return str(folder) if folder is not None else None

    @_exclusive_frontend_call
    def open_project(self, folder: str) -> ProjectPayload:
        self._session.open_project(Path(folder))
        return self._project_payload()

    @_exclusive_frontend_call
    def get_recent_projects(self) -> list[RecentProjectPayload]:
        """Most recently opened first, the open project included."""
        return serialize_recent_projects(self._session.recent_projects())

    @_exclusive_frontend_call
    def open_recent_project(self, folder: str) -> ProjectPayload:
        self._session.open_recent_project(Path(folder))
        return self._project_payload()

    @_exclusive_frontend_call
    def close_project(self) -> list[RecentProjectPayload]:
        """Close the open project (nothing on disk changes); the recent projects to show."""
        self._session.close_project()
        return serialize_recent_projects(self._session.recent_projects())

    @_exclusive_frontend_call
    def remove_recent_project(self, folder: str) -> list[RecentProjectPayload]:
        """Take a project off the recent list (nothing on disk changes); the updated list."""
        self._session.forget_recent_project(Path(folder))
        return serialize_recent_projects(self._session.recent_projects())

    @_exclusive_frontend_call
    def get_project(self) -> ProjectPayload:
        return self._project_payload()

    @_exclusive_frontend_call
    def get_working_status(self) -> WorkingStatusPayload:
        return serialize_working_status(get_working_status(self._session.repository))

    # Snapshots

    @_exclusive_frontend_call
    def get_unsaved_changes(self) -> UnsavedChangesPayload:
        return serialize_unsaved_changes(describe_unsaved_changes(self._session.repository))

    @_exclusive_frontend_call
    def prepare_snapshot(self) -> PendingSnapshotPayload:
        repository = self._session.repository
        return {
            **serialize_unsaved_changes(describe_unsaved_changes(repository)),
            "suggestedLabel": suggest_next_label(repository),
        }

    @_exclusive_frontend_call
    def create_snapshot(self, label: str, note: str) -> SnapshotCreatedPayload:
        creation = create_snapshot(self._session.repository, label, note)
        return serialize_snapshot_creation(creation, self._project_payload())

    @_exclusive_frontend_call
    def update_note(self, snapshot_id: str, note: str) -> ProjectPayload:
        self._session.repository.update_note(snapshot_id, note)
        return self._project_payload()

    @_exclusive_frontend_call
    def rename_branch(self, branch_id: str, name: str) -> ProjectPayload:
        """An empty name brings back the automatic one ("branch from v1.0")."""
        self._session.repository.rename_branch(branch_id, name)
        return self._project_payload()

    @_exclusive_frontend_call
    def get_external_samples(self) -> list[ExternalSamplePayload]:
        """Samples the set on disk uses from outside the project folder."""
        samples = list_current_external_samples(self._session.repository)
        return serialize_external_samples(samples)

    # Audio previews

    @_exclusive_frontend_call
    def choose_preview(self, snapshot_id: str) -> ProjectPayload | None:
        """Ask for an audio file (a mix exported from the DAW) and attach it to the version.

        None when the file choice is cancelled.
        """
        self._session.repository.get_snapshot(snapshot_id)  # fail before asking for a file
        audio_file = self._dialogs.choose_audio_file()
        if audio_file is None:
            return None
        attach_preview(self._session.repository, snapshot_id, audio_file)
        return self._project_payload()

    @_exclusive_frontend_call
    def remove_preview(self, snapshot_id: str) -> ProjectPayload:
        remove_preview(self._session.repository, snapshot_id)
        return self._project_payload()

    @_exclusive_frontend_call
    def download_preview(self, snapshot_id: str) -> str | None:
        """Ask where to download the version's audio preview to; the saved path, or None."""
        _stored_path, file_name = get_preview_file(self._session.repository, snapshot_id)
        target = self._dialogs.choose_save_path(file_name)
        if target is None:
            return None
        save_preview_copy(self._session.repository, snapshot_id, target)
        return str(target)

    # Cleaning up

    @_exclusive_frontend_call
    def get_deletion_plan(self, snapshot_id: str) -> DeletionPlanPayload:
        """What deleting the version would do; nothing changes yet."""
        return serialize_deletion_plan(plan_deletion(self._session.repository, snapshot_id))

    @_exclusive_frontend_call
    def delete_version(self, snapshot_id: str, with_later_versions: bool = False) -> DeletedPayload:
        """With `with_later_versions`, everything saved from it goes too."""
        result = delete_version(self._session.repository, snapshot_id, with_later_versions)
        return serialize_deletion(result, self._project_payload())

    @_exclusive_frontend_call
    def get_cleanup_plan(self) -> CleanupPlanPayload:
        """How much space "Clean up history" would free; nothing is removed yet."""
        return serialize_cleanup_plan(plan_cleanup(self._session.repository))

    @_exclusive_frontend_call
    def clean_up_history(self) -> CleanupResultPayload:
        return serialize_cleanup_result(clean_up(self._session.repository))

    @_exclusive_frontend_call
    def get_history_removal_plan(self) -> HistoryRemovalPlanPayload:
        """What "Delete project history" would throw away; nothing is removed yet."""
        return serialize_history_removal_plan(plan_history_removal(self._session.repository))

    @_exclusive_frontend_call
    def delete_project_history(self) -> list[RecentProjectPayload]:
        """Close the project and move its history to the Recycle Bin; the recent projects left."""
        if self._shell is None:
            raise DawlogueError("Deleting a project's history is not available in this setup.")
        delete_project_history(self._session, self._shell.move_to_trash)
        return serialize_recent_projects(self._session.recent_projects())

    # Restore and copies

    @_exclusive_frontend_call
    def restore_snapshot(self, snapshot_id: str) -> RestoredPayload:
        result = restore_into_working_project(self._session.repository, snapshot_id)
        return serialize_restore(result, self._project_payload())

    @_exclusive_frontend_call
    def restore_snapshot_as_copy(self, snapshot_id: str) -> CopiedPayload | None:
        """Ask where to put it, then write the version into a new '<project> <label>' folder."""
        self._session.repository.get_snapshot(snapshot_id)  # fail before asking for a folder
        parent_folder = self._dialogs.choose_folder()
        if parent_folder is None:
            return None
        result = restore_as_named_copy(self._session.repository, snapshot_id, parent_folder)
        return serialize_copy(result)

    # The project's DAW

    @_exclusive_frontend_call
    def is_daw_running(self) -> bool:
        """Whether the open project's DAW is running (False without an open project)."""
        if not self._session.has_open_project:
            return False
        return self._daw_programs.is_running(self._session.repository.daw)

    @_exclusive_frontend_call
    def open_working_set(self) -> None:
        """Open the set of the version the project folder is on, in the project's DAW."""
        self._daw_programs.open_set(working_set_path(self._session.repository))

    @_exclusive_frontend_call
    def show_project_folder(self) -> None:
        """Open the project folder in Explorer, Finder or the Linux file manager."""
        if self._shell is None:
            raise DawlogueError("Showing folders is not available in this setup.")
        self._shell.open_folder(self._session.repository.project_folder)

    @_exclusive_frontend_call
    def open_set_in_daw(self, set_path: str) -> None:
        """Open a set the app wrote itself, such as a copy, in the project's DAW."""
        self._daw_programs.open_set(existing_set_path(self._session.repository, set_path))

    # Problem reports

    @_exclusive_frontend_call
    def get_problem_report_info(self) -> ProblemReportInfoPayload:
        """Where reports go, and the details of this setup that every report includes."""
        return {"emailAddress": PROBLEM_REPORT_EMAIL, "setup": self._describe_setup()}

    @_exclusive_frontend_call
    def choose_report_screenshots(self) -> list[str]:
        """Pick screenshots to add to the report; empty when cancelled."""
        return [str(path) for path in self._dialogs.choose_image_files()]

    @_exclusive_frontend_call
    def prepare_problem_report(
        self, description: str, screenshot_paths: list[str]
    ) -> PreparedReportPayload:
        """Save the report zip and show it in its folder; write_problem_email opens the email."""
        shell, log_folder, report_folder = self._report_tools()
        report = create_problem_report(
            report_folder,
            log_folder.folder,
            self._describe_setup(),
            description,
            [Path(path) for path in screenshot_paths],
            datetime.now().astimezone(),
        )
        shell.show_file(report.path)
        return {
            "fileName": report.path.name,
            "sizeBytes": report.size_bytes,
            "isTooBigForEmail": report.is_too_big_for_email,
        }

    @_exclusive_frontend_call
    def write_problem_email(
        self, service: str, description: str, report_file_name: str | None
    ) -> bool:
        """Open a new email to the report address in Gmail, Outlook.com or the email program,
        asking for the report file when there is one. False when nothing could open it."""
        shell, _, _ = self._report_tools()
        try:
            email_service = EmailService(service)
        except ValueError as error:
            raise DawlogueError(f"Unknown way to write an email: '{service}'.") from error
        link = compose_problem_email(
            email_service, self._describe_setup(), description, report_file_name
        )
        return shell.open_link(link)

    def _report_tools(self) -> tuple[SystemShell, LogFolder, Path]:
        if self._shell is None or self._log_folder is None or self._report_folder is None:
            raise DawlogueError("Problem reports are not available in this setup.")
        return self._shell, self._log_folder, self._report_folder

    def _describe_setup(self) -> str:
        head = self._session.repository.head_snapshot() if self._session.has_open_project else None
        summary = head.project_summary if head else None
        return describe_setup(summary.saved_with if summary else None)

    def _project_payload(self) -> ProjectPayload:
        repository = self._session.repository
        return serialize_project(repository, get_working_status(repository), self._previews)
