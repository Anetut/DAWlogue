"""Frontend calls for "Discard changes": the project folder back as the snapshot it is on, without
keeping what changed (services/history/discard.py)."""

from redawnance.api.frontend_api_base import FrontendApiBase
from redawnance.api.frontend_call import exclusive_frontend_call
from redawnance.api.payloads.history import DiscardedPayload, DiscardPlanPayload
from redawnance.errors import RedawnanceError
from redawnance.services.history.discard import discard_changes, plan_discard
from redawnance.texts import texts


class DiscardCalls(FrontendApiBase):
    @exclusive_frontend_call
    def get_discard_plan(self) -> DiscardPlanPayload:
        """What discarding would do; nothing changes yet."""
        plan = plan_discard(self._session.repository)
        return {
            "putBack": list(plan.put_back),
            "broughtBack": list(plan.brought_back),
            "newFiles": list(plan.new_files),
        }

    @exclusive_frontend_call
    def discard_changes(self, new_files_to_remove: list[str]) -> DiscardedPayload:
        """Put the folder back; the new files chosen go to the Recycle Bin, the others stay."""
        if self._shell is None:
            raise RedawnanceError(texts().app.recycle_bin_unavailable)
        result = discard_changes(
            self._session.repository, self._shell.move_to_trash, new_files_to_remove
        )
        return {
            "putBackCount": len(result.put_back) + len(result.brought_back),
            "removedCount": len(result.removed),
            "notMoved": list(result.not_moved),
            "project": self._project_payload(),
        }
