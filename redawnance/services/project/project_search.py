"""One search for projects at a time, on a thread of its own: the window asks how it is going and
may cancel it. It never takes the API lock (it only reads folder names), so the window stays free
while a big drive is searched.
"""

import threading
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

from redawnance.core.daw import DawFormat
from redawnance.core.models.project_search_progress import ProjectSearchProgress
from redawnance.daws.registry import SUPPORTED_DAWS
from redawnance.services.project.project_finder import find_projects


class ProjectSearch:
    def __init__(self, daws: Sequence[DawFormat] = SUPPORTED_DAWS) -> None:
        self._daws = daws
        self._lock = threading.Lock()
        self._progress = ProjectSearchProgress()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self, folder: Path) -> ProjectSearchProgress:
        """Search `folder`, ending a search still running first."""
        self.cancel()
        if self._thread is not None:
            self._thread.join()
        self._stop = threading.Event()
        with self._lock:
            self._progress = ProjectSearchProgress(folder=folder, is_running=True)
        self._thread = threading.Thread(
            target=self._run, args=(folder, self._stop), name="project-search", daemon=True
        )
        self._thread.start()
        return self.progress()

    def progress(self) -> ProjectSearchProgress:
        with self._lock:
            return self._progress

    def cancel(self) -> ProjectSearchProgress:
        self._stop.set()
        return self.progress()

    def wait(self, timeout: float | None = None) -> None:
        """For tests and quitting: until the search ended."""
        if self._thread is not None:
            self._thread.join(timeout)

    def _run(self, folder: Path, stop: threading.Event) -> None:
        for found in find_projects(folder, self._daws, stop.is_set, self._looking_at):
            with self._lock:
                self._progress = replace(self._progress, found=(*self._progress.found, found))
        with self._lock:
            self._progress = replace(
                self._progress, is_running=False, current_folder=None, was_cancelled=stop.is_set()
            )

    def _looking_at(self, folder: Path) -> None:
        with self._lock:
            self._progress = replace(
                self._progress,
                folders_looked_at=self._progress.folders_looked_at + 1,
                current_folder=folder,
            )
