"""Texts about the app itself: unexpected errors and parts this setup does not have."""

from redawnance.constants import APP_NAME


class AppTexts:
    def something_went_wrong(self, error: object) -> str:
        return f"Something went wrong: {error}"

    no_log_folder = "There's no log folder in this setup."
    showing_folders_unavailable = "Showing folders isn't available in this setup."
    recycle_bin_unavailable = "Moving files to the Recycle Bin isn't available in this setup."
    history_removal_unavailable = "Deleting a project's history isn't available in this setup."
    problem_reports_unavailable = "Problem reports aren't available in this setup."

    login_start_unavailable = f"Starting {APP_NAME} when you log in isn't available here."

    def cannot_change_login_start(self, error: object) -> str:
        return f"Couldn't change whether {APP_NAME} starts when you log in: {error}"

    tray_open = f"Open {APP_NAME}"
    tray_quit = f"Quit {APP_NAME}"
    still_running_title = f"{APP_NAME} is still running"
    still_running_message = (
        "It still keeps each save of your set. Open or quit it from this icon, or change this in "
        "Settings."
    )

    def unsaved_changes_title(self, daw_name: str) -> str:
        return f"Unsaved changes in {daw_name}"

    def unsaved_changes_message(
        self, set_name: str | None, minutes: int, save_shortcut: str, keeps_every_save: bool
    ) -> str:
        """`set_name` None: a set never saved. `keeps_every_save`: its saves are in a history."""
        duration = f"{minutes} minute" if minutes == 1 else f"{minutes} minutes"
        if set_name is None:
            return (
                f"Your new set has had changes for {duration} but was never saved. "
                f"Press {save_shortcut} to save it."
            )
        advice = (
            f"Press {save_shortcut} to save: {APP_NAME} keeps every save, so you can always go "
            "back."
            if keeps_every_save
            else f"Press {save_shortcut} to save them."
        )
        return f"“{set_name}” has had unsaved changes for {duration}. {advice}"
