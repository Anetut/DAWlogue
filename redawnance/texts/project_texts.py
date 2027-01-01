"""Texts about opening a project folder and its sets."""

from redawnance.constants import APP_NAME


class ProjectTexts:
    open_folder_first = "Open a project first."
    no_saved_set_to_open = "There's no saved set to open yet."

    def set_missing(self, set_path: str) -> str:
        return f"'{set_path}' isn't in the project folder."

    def search_folder_gone(self, folder_name: str) -> str:
        return f"'{folder_name}' isn't there anymore."

    def project_folder_gone(self, name: str, folder: str) -> str:
        return (
            f"'{name}' isn't at {folder} anymore. Its drive may be unplugged, or it was moved or "
            "renamed. Nothing was changed. Plug the drive back in, or relink the project to where "
            "it is now."
        )

    def project_folder_replaced(self, name: str) -> str:
        return (
            f"The folder '{name}' was replaced by another one (a copy, a backup or a sync). "
            "Nothing was changed. Relink the project to use the folder that's there now."
        )

    def history_folder_gone(self, name: str) -> str:
        return (
            f"The history of '{name}' was deleted while the project was open. Start a new "
            "history, or close the project."
        )

    def not_the_same_project(self, chosen: str, project: str) -> str:
        return (
            f"'{chosen}' isn't '{project}': it holds another project, or none. Choose the folder "
            f"'{project}' is in now."
        )

    def folder_unreadable(self, folder: str, reason: str | None) -> str:
        return (
            f"{APP_NAME} can't read the folder '{folder}' ({reason}), so it can't keep anything "
            "until it can."
            + _ways(
                "Give your account access to the folder.",
                "Move the folder out of the project.",
            )
        )

    project_folder_itself = "the project folder itself"  # in folder_unreadable

    def path_too_long(self, path: str, long_paths_turned_off: bool) -> str:
        return (
            f"The path to '{path}' is too long for this computer (over 260 characters on "
            f"Windows), so {APP_NAME} can't keep anything until it's shorter."
            + _ways(
                "Shorten some folder or file names on the way to it.",
                "Move the project closer to the top of the drive.",
                *(
                    ['Turn on "Enable Win32 long paths" in Windows (needs an administrator).']
                    if long_paths_turned_off
                    else []
                ),
            )
        )

    def not_a_project_file(self, file_name: str) -> str:
        return f"'{file_name}' isn't in the project folder anymore."

    def not_an_existing_set(self, file_name: str, set_file_extension: str) -> str:
        return f"'{file_name}' isn't an existing set ({set_file_extension})."

    def folder_gone(self, folder_name: str, parent_folder: str) -> str:
        return (
            f"'{folder_name}' isn't in {parent_folder} anymore. It may have been moved, renamed "
            "or deleted, or its drive is unplugged."
        )

    def supported_set(self, daw_name: str, set_file_extension: str) -> str:
        """One kind of set the app reads: "Ableton Live set (.als)"."""
        return f"{daw_name} set ({set_file_extension})"

    supported_sets_separator = " or "

    def no_set_in_folder(self, supported_sets: str, folder_name: str) -> str:
        return (
            f"There's no {supported_sets} in '{folder_name}'. Choose the folder that holds your "
            "set."
        )

    def no_set_in_folder_or_history(self, supported_sets: str, folder_name: str) -> str:
        return f"There's no {supported_sets} in '{folder_name}' or its history."

    def unsupported_daw(self, daw_id: str) -> str:
        return (
            f"This project is for a music program this version of {APP_NAME} doesn't support "
            f"({daw_id}). Update the app to open it."
        )

    def history_for_another_daw(
        self,
        folder_name: str,
        daw_name: str,
        other_daw_name: str,
        other_set_file_extension: str,
        history_folder_name: str,
    ) -> str:
        return (
            f"The history in '{folder_name}' is for {daw_name}, but the folder holds "
            f"{other_daw_name} sets ({other_set_file_extension}). Open the {daw_name} project's "
            f"own folder, or move the {history_folder_name} folder out to start a new history "
            "here."
        )

    def open_in_another_window(self, project_name: str) -> str:
        return (
            f"'{project_name}' is already open in another {APP_NAME} window. Use that window, or "
            "close the project there."
        )

    # Why a ticked history stays, in Find projects' "Delete histories": shown beside its name.
    history_open_elsewhere = f"Open in another {APP_NAME} window"
    no_history_any_more = "No history here any more"
    history_is_a_link = "Its history folder is a link to another place"
    history_unreachable = "Its history folder can't be changed"


def _ways(*ways: str) -> str:
    """Ways to fix something, after an empty line, each on a line of its own (the window keeps
    the line breaks)."""
    return "\n\nTo fix it, do one of these:" + "".join(f"\n• {way}" for way in ways)
