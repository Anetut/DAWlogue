"""Methods callable from TypeScript as `window.pywebview.api.<method_name>(...)`.

Every public method returns JSON-serializable data (see payloads.py). Raising an AbletonVcsError
rejects the JavaScript promise with the error's message. pywebview calls these from worker
threads, so every call runs under one lock: two operations never touch the history at once.
"""

import functools
import logging
import re
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Concatenate, Protocol

from ableton_vcs import __version__
from ableton_vcs.api.payloads import (
    AppInfo,
    CopiedPayload,
    ExternalSamplePayload,
    PendingSnapshotPayload,
    ProjectPayload,
    RestoredPayload,
    SnapshotCreatedPayload,
    UnsavedChangesPayload,
    WorkingStatusPayload,
)
from ableton_vcs.api.serializers import serialize_project, serialize_working_status
from ableton_vcs.constants import ABLETON_SET_EXTENSION, APP_NAME
from ableton_vcs.errors import AbletonVcsError
from ableton_vcs.services.app_session import AppSession
from ableton_vcs.services.external_samples import list_current_external_samples
from ableton_vcs.services.restore_service import restore_as_copy, restore_into_working_project
from ableton_vcs.services.snapshot_service import (
    create_snapshot,
    describe_unsaved_changes,
    suggest_next_label,
)
from ableton_vcs.services.working_status import get_working_status

_logger = logging.getLogger(__name__)
_WINDOWS_FORBIDDEN_NAME_CHARACTERS = re.compile(r'[<>:"/\\|?*]')
_MAXIMUM_COPY_NUMBER = 999


class NativeDialogs(Protocol):
    def choose_folder(self) -> Path | None: ...


class AbletonApp(Protocol):
    def is_running(self) -> bool: ...

    def open_set(self, set_path: Path) -> None: ...


def _exclusive_frontend_call[**Parameters, Result](
    method: Callable[Concatenate["FrontendApi", Parameters], Result],
) -> Callable[Concatenate["FrontendApi", Parameters], Result]:
    """Serialize calls and turn unexpected exceptions into a readable, logged error."""

    @functools.wraps(method)
    def wrapper(
        self: "FrontendApi", /, *args: Parameters.args, **kwargs: Parameters.kwargs
    ) -> Result:
        with self._lock:
            try:
                return method(self, *args, **kwargs)
            except AbletonVcsError:
                raise
            except Exception as error:
                _logger.exception("Unexpected error in %s", method.__name__)
                raise AbletonVcsError(f"Something went wrong: {error}") from error

    return wrapper


class FrontendApi:
    """Facade exposing the application's use cases to the web frontend."""

    def __init__(self, session: AppSession, dialogs: NativeDialogs, ableton: AbletonApp) -> None:
        self._session = session
        self._dialogs = dialogs
        self._ableton = ableton
        self._lock = threading.RLock()

    def get_app_info(self) -> AppInfo:
        """Return the application name and version shown in the window header."""
        return {"name": APP_NAME, "version": __version__}

    @_exclusive_frontend_call
    def reopen_last_project(self) -> ProjectPayload | None:
        return self._project_payload() if self._session.reopen_last_project() else None

    @_exclusive_frontend_call
    def choose_and_open_project(self) -> ProjectPayload | None:
        folder = self._dialogs.choose_folder()
        if folder is None:
            return None
        self._session.open_project(folder)
        return self._project_payload()

    @_exclusive_frontend_call
    def get_project(self) -> ProjectPayload:
        return self._project_payload()

    @_exclusive_frontend_call
    def get_working_status(self) -> WorkingStatusPayload:
        return serialize_working_status(get_working_status(self._session.repository))

    @_exclusive_frontend_call
    def get_unsaved_changes(self) -> UnsavedChangesPayload:
        return self._unsaved_changes_payload()

    @_exclusive_frontend_call
    def prepare_snapshot(self) -> PendingSnapshotPayload:
        return {
            **self._unsaved_changes_payload(),
            "suggestedLabel": suggest_next_label(self._session.repository),
        }

    @_exclusive_frontend_call
    def create_snapshot(self, label: str, note: str) -> SnapshotCreatedPayload:
        creation = create_snapshot(self._session.repository, label, note)
        return {
            "snapshotId": creation.snapshot.snapshot_id,
            "externalSamplePaths": list(creation.external_sample_paths),
            "project": self._project_payload(),
        }

    @_exclusive_frontend_call
    def restore_snapshot(self, snapshot_id: str) -> RestoredPayload:
        result = restore_into_working_project(self._session.repository, snapshot_id)
        safety_snapshot = result.safety_snapshot
        return {
            "restoredLabel": result.restored_snapshot.label,
            "safetySnapshotLabel": safety_snapshot.label if safety_snapshot else None,
            "project": self._project_payload(),
        }

    @_exclusive_frontend_call
    def restore_snapshot_as_copy(self, snapshot_id: str) -> CopiedPayload | None:
        """Ask where to put it, then write the version into a new '<project> <label>' folder."""
        repository = self._session.repository
        snapshot = repository.get_snapshot(snapshot_id)
        parent_folder = self._dialogs.choose_folder()
        if parent_folder is None:
            return None
        folder_name = _safe_folder_name(f"{repository.project_folder.name} {snapshot.label}")
        result = restore_as_copy(repository, snapshot_id, _free_folder(parent_folder, folder_name))
        destination = result.main_set_path.parent if result.main_set_path else None
        return {
            "label": snapshot.label,
            "folder": str(destination or parent_folder / folder_name),
            "mainSetPath": str(result.main_set_path) if result.main_set_path else None,
        }

    @_exclusive_frontend_call
    def open_set_in_ableton(self, set_path: str) -> None:
        """Open a set the app wrote itself, such as a copy, in Ableton."""
        path = Path(set_path)
        if path.suffix.lower() != ABLETON_SET_EXTENSION or not path.is_file():
            raise AbletonVcsError(f"'{path.name}' is not an Ableton set that exists.")
        self._ableton.open_set(path)

    @_exclusive_frontend_call
    def get_external_samples(self) -> list[ExternalSamplePayload]:
        """Samples the set on disk uses from outside the project folder."""
        return [
            {"path": sample.path, "isMissing": sample.is_missing}
            for sample in list_current_external_samples(self._session.repository)
        ]

    @_exclusive_frontend_call
    def is_ableton_running(self) -> bool:
        return self._ableton.is_running()

    @_exclusive_frontend_call
    def open_working_set(self) -> None:
        """Open the set of the version the project folder is on, in Ableton."""
        repository = self._session.repository
        head = repository.head_snapshot()
        if head is None or head.main_set_path is None:
            raise AbletonVcsError("There is no saved set to open yet.")
        set_path = repository.project_folder / head.main_set_path
        if not set_path.is_file():
            raise AbletonVcsError(f"'{head.main_set_path}' is missing from the project folder.")
        self._ableton.open_set(set_path)

    def _unsaved_changes_payload(self) -> UnsavedChangesPayload:
        unsaved = describe_unsaved_changes(self._session.repository)
        match = unsaved.matching_version
        return {
            "isModified": unsaved.is_modified,
            "changeSummary": list(unsaved.change_summary.lines),
            "matchingVersion": (
                {"label": match.snapshot.label, "isExact": match.is_exact} if match else None
            ),
        }

    def _project_payload(self) -> ProjectPayload:
        repository = self._session.repository
        return serialize_project(repository, get_working_status(repository))


def _safe_folder_name(name: str) -> str:
    """A label may contain characters Windows does not allow in folder names."""
    cleaned = _WINDOWS_FORBIDDEN_NAME_CHARACTERS.sub("-", name)
    return cleaned.strip().rstrip(".") or "Restored project"


def _free_folder(parent: Path, name: str) -> Path:
    """'<name>', or '<name> (2)', '<name> (3)'… when that folder is already there."""
    candidate = parent / name
    for number in range(2, _MAXIMUM_COPY_NUMBER + 1):
        if not candidate.exists():
            return candidate
        candidate = parent / f"{name} ({number})"
    raise AbletonVcsError(f"Too many copies named '{name}' in '{parent}'.")
