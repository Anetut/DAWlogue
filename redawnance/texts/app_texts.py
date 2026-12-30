"""Texts about the app itself: unexpected errors and parts this setup does not have."""


class AppTexts:
    def something_went_wrong(self, error: object) -> str:
        return f"Something went wrong: {error}"

    no_log_folder = "There is no log folder in this setup."
    showing_folders_unavailable = "Showing folders is not available in this setup."
    recycle_bin_unavailable = "Moving files to the Recycle Bin is not available in this setup."
    history_removal_unavailable = "Deleting a project's history is not available in this setup."
    problem_reports_unavailable = "Problem reports are not available in this setup."

    login_start_unavailable = "Starting ReDAWnance when you log in is not available on this system."

    def cannot_change_login_start(self, error: object) -> str:
        return f"Could not change whether ReDAWnance starts when you log in: {error}"

    tray_open = "Open ReDAWnance"
    tray_quit = "Quit ReDAWnance"
    still_running_title = "ReDAWnance is still running"
    still_running_message = (
        "It keeps a save each time you save your set. Open it, or quit it, from this icon. "
        "To have closing quit instead, turn it off in Settings."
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
                f"Save it with {save_shortcut} to keep it."
            )
        advice = (
            f"Save with {save_shortcut}: ReDAWnance keeps every save, so you can always go back."
            if keeps_every_save
            else f"Save with {save_shortcut} to keep them."
        )
        return f"“{set_name}” has had unsaved changes for {duration}. {advice}"
