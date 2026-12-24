"""Texts about the app itself: unexpected errors and parts this setup does not have."""


class AppTexts:
    def something_went_wrong(self, error: object) -> str:
        return f"Something went wrong: {error}"

    no_log_folder = "There is no log folder in this setup."
    showing_folders_unavailable = "Showing folders is not available in this setup."
    recycle_bin_unavailable = "Moving files to the Recycle Bin is not available in this setup."
    history_removal_unavailable = "Deleting a project's history is not available in this setup."
    problem_reports_unavailable = "Problem reports are not available in this setup."
