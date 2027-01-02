"""Frontend calls for the tour: it runs on a sample song of its own (services/project/tour_song.py),
made anew each time and deleted after, and the project open before it opens again at the end.

The sample song joins no list and is never reopened on the next start: if the app quits during the
tour, the user's own project is what opens next time.
"""

import logging
from pathlib import Path

from redawnance.api.frontend_api_base import FrontendApiBase
from redawnance.api.frontend_call import exclusive_frontend_call
from redawnance.api.payloads.project import ProjectPayload
from redawnance.errors import RedawnanceError
from redawnance.services.project.tour_song import make_tour_song, remove_tour_song, tour_folder

_logger = logging.getLogger(__name__)


class TourCalls(FrontendApiBase):
    _is_touring = False
    _open_before_tour: Path | None = None  # what end_tour opens again; None: the start screen

    @exclusive_frontend_call
    def start_tour(self) -> ProjectPayload:
        """Open the sample song, made anew (a tour started again starts over). The start screen
        stops offering the tour."""
        if self._is_touring:
            self._session.close_project(remember=False)  # lets its folder be emptied
        else:
            self._open_before_tour = self._session.open_project_folder
        self._session.close_tour_offer()
        folder = make_tour_song(tour_folder())
        self._session.open_project(folder, remember=False)
        self._is_touring = True
        self._start_watching(self._session.repository)
        return self._project_payload()

    @exclusive_frontend_call
    def end_tour(self) -> ProjectPayload | None:
        """Close and delete the sample song, then open the project open before the tour; None
        when there was none, or it can't be opened now (the start screen lists it)."""
        if not self._is_touring:
            return self._project_payload() if self._session.has_open_project else None
        self._is_touring = False
        self._session.close_project(remember=False)
        remove_tour_song(tour_folder())
        before, self._open_before_tour = self._open_before_tour, None
        if before is None:
            return None
        try:
            self._session.open_project(before)
            self._start_watching(self._session.repository)
        except RedawnanceError:
            _logger.warning("Could not open %s again after the tour", before, exc_info=True)
            self._session.close_project()
            return None
        return self._project_payload()
