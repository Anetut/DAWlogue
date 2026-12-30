"""Texts about opening a project folder and its sets."""


class ProjectTexts:
    open_folder_first = "Open a project folder first."
    no_saved_set_to_open = "There is no saved set to open yet."

    def set_missing(self, set_path: str) -> str:
        return f"'{set_path}' is missing from the project folder."

    def search_folder_gone(self, folder_name: str) -> str:
        return f"'{folder_name}' can't be searched: it isn't there anymore."

    def project_folder_gone(self, name: str, folder: str) -> str:
        return (
            f"The project folder '{name}' isn't at {folder} anymore: its drive may be "
            "disconnected, or it was moved or renamed. Nothing was kept or changed. When it is "
            "back there, ReDAWnance carries on by itself; if it moved, relink it to where it is "
            "now."
        )

    def project_folder_replaced(self, name: str) -> str:
        return (
            f"The folder '{name}' isn't the one ReDAWnance opened anymore: another folder (a "
            "copy, or one put back from a backup or a sync) is in its place. Nothing was kept "
            "or changed. Relink the project to work with the folder that is there now."
        )

    def history_folder_gone(self, name: str) -> str:
        return (
            f"The history folder of '{name}' was removed while the project was open, so "
            "ReDAWnance keeps and changes nothing in it. Start a new history to keep versions of "
            "the project as it is now, or close the project."
        )

    def not_the_same_project(self, chosen: str, project: str) -> str:
        return (
            f"'{chosen}' isn't '{project}': it holds another project's history, or none. Choose "
            f"the folder '{project}' is in now. Nothing was opened or changed."
        )

    def folder_unreadable(self, folder: str, reason: str | None) -> str:
        return (
            f"ReDAWnance can't read the folder '{folder}' in this project ({reason}), so it can't "
            "tell which files are in it, and keeps and changes nothing until it can."
            + _ways(
                "Give your account access to the folder.",
                "Move the folder out of the project.",
            )
        )

    project_folder_itself = "the project folder itself"  # in folder_unreadable

    def path_too_long(self, path: str, long_paths_turned_off: bool) -> str:
        return (
            f"The path to '{path}' in this project is longer than this computer can read (on "
            "Windows, 260 characters), so ReDAWnance can't tell what's in it, and keeps and "
            "changes nothing until it can."
            + _ways(
                "Shorten some folder or file names on the way to it.",
                "Move the project folder closer to the top of the drive.",
                *(
                    [
                        'Turn on long paths in Windows (the setting "Enable Win32 long paths", '
                        "which needs an administrator)."
                    ]
                    if long_paths_turned_off
                    else []
                ),
            )
        )

    def not_a_project_file(self, file_name: str) -> str:
        return f"'{file_name}' is not in the project folder anymore."

    def not_an_existing_set(self, file_name: str, set_file_extension: str) -> str:
        return f"'{file_name}' is not an existing set ({set_file_extension})."

    def folder_gone(self, folder_name: str, parent_folder: str) -> str:
        return (
            f"'{folder_name}' is no longer in {parent_folder}. It may have been moved, renamed or "
            "deleted, or its drive is not connected."
        )

    def supported_set(self, daw_name: str, set_file_extension: str) -> str:
        """One kind of set the app reads: "Ableton Live set (.als)"."""
        return f"{daw_name} set ({set_file_extension})"

    supported_sets_separator = " or "

    def no_set_in_folder(self, supported_sets: str, folder_name: str) -> str:
        return (
            f"No {supported_sets} found in '{folder_name}'. Choose the project folder that "
            "contains your set."
        )

    def no_set_in_folder_or_history(self, supported_sets: str, folder_name: str) -> str:
        return f"No {supported_sets} found in '{folder_name}' or its history."

    def unsupported_daw(self, daw_id: str) -> str:
        return (
            "This project is for a music program this version of ReDAWnance does not support "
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
            f"own folder, or move the {history_folder_name} folder out of this one to start a new "
            "history here."
        )

    def open_in_another_window(self, project_name: str) -> str:
        return (
            f"'{project_name}' is already open in another ReDAWnance window. Close it there, or "
            "switch to that window."
        )


def _ways(*ways: str) -> str:
    """Ways to fix something, after an empty line, each on a line of its own (the window keeps
    the line breaks)."""
    return "\n\nTo fix it, do one of these:" + "".join(f"\n• {way}" for way in ways)
