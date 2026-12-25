"""Texts about the app itself: unexpected errors and parts this setup does not have."""


class AppTexts:
    def something_went_wrong(self, error: object) -> str:
        return f"Something went wrong: {error}"

    no_log_folder = "There is no log folder in this setup."
    showing_folders_unavailable = "Showing folders is not available in this setup."
    recycle_bin_unavailable = "Moving files to the Recycle Bin is not available in this setup."
    history_removal_unavailable = "Deleting a project's history is not available in this setup."
    problem_reports_unavailable = "Problem reports are not available in this setup."

    login_start_unavailable = "Starting DAWlogue when you log in is not available on this system."

    def cannot_change_login_start(self, error: object) -> str:
        return f"Could not change whether DAWlogue starts when you log in: {error}"

    tray_open = "Open DAWlogue"
    tray_quit = "Quit DAWlogue"
    still_running_title = "DAWlogue is still running"
    still_running_message = (
        "It keeps a save each time you save your set. Open it, or quit it, from this icon. "
        "To have closing quit instead, turn it off in Settings."
    )
