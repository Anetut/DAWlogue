"""Texts about restoring a version and saving it as a copy."""


class RestoreTexts:
    def folder_not_empty(self, folder: str) -> str:
        return f"'{folder}' is not empty. Choose an empty folder."

    def copy_failed(self, error: object) -> str:
        return f"Could not write the copy ({error}). Nothing was left in its folder."

    def copy_partly_failed(self, error: object) -> str:
        return f"Could not write the copy ({error}), and some of its files are left in its folder."

    def files_in_use(self, named_files: str, daw_name: str) -> str:
        """`named_files`: "'a.wav', 'b.wav'" or with `more_files` after it."""
        return (
            f"Nothing was changed: {named_files} can't be changed right now, because another "
            f"program has them open (or they are read-only). Close the set in {daw_name}, then "
            "restore again."
        )

    def discard_files_in_use(self, named_files: str, daw_name: str) -> str:
        return (
            f"Nothing was changed: {named_files} can't be changed right now, because another "
            f"program has them open (or they are read-only). Close the set in {daw_name}, then "
            "discard again."
        )

    @property
    def nothing_to_go_back_to(self) -> str:
        return "There is no version to go back to yet."

    def more_files(self, count: int) -> str:
        """Follows the files named in a message: "'a.wav', 'b.wav' and 3 more"."""
        return f" and {count} more"

    def changes_are_safe_in(self, name: str) -> str:
        """Added to a failed restore's message: where the unsnapshotted changes went first."""
        return f" Changes that were not kept yet are safe in {name}."

    a_save = "a save"  # where unsnapshotted changes went, when they were kept as a save

    def outside_the_folder(self, path: str) -> str:
        return (
            f"'{path}' would be written outside the project folder (through a linked folder, or "
            "a damaged history), so nothing was changed."
        )

    def write_failed(self, reason: str | None, file_name: str | None, daw_name: str) -> str:
        return (
            f"Restoring stopped because a file could not be written ({reason}: {file_name}). "
            f"Nothing in the project was changed. Close the set in {daw_name}, make sure the disk "
            "has room, and try again."
        )

    def write_partly_failed(self, reason: str | None, file_name: str | None) -> str:
        return (
            f"Restoring stopped because a file could not be written ({reason}: {file_name}), "
            "and the project folder could not be put back as it was: some files are from the "
            "version, some from before. A file that could not go back waits next to its place, "
            "named '….replaced'."
        )

    def what_was_there_is_in(self, name: str) -> str:
        """Added to a restore that stopped halfway: the version holding the folder as before."""
        return f" Everything the project held before is in {name}: go back to it to fix this."

    # A copy's folder name when the version's label has nothing a folder name can use.
    copy_folder_fallback_name = "Restored project"

    def too_many_copies(self, name: str, parent_folder: str) -> str:
        return f"Too many copies named '{name}' in '{parent_folder}'."

    # Why a name typed for a copy can't be its folder's name (core/folder_name_rules.py).
    copy_name_empty = "Give the copy a name."

    def copy_name_characters(self, characters: str) -> str:
        return f"A folder name can't have any of these: {characters}"

    copy_name_ending = "A folder name can't end with a dot or a space."

    def copy_name_reserved(self, name: str) -> str:
        return f"'{name}' is a name Windows keeps for itself. Choose another one."

    def copy_name_too_long(self, maximum: int) -> str:
        return f"A folder name can have at most {maximum} characters."

    def copy_name_taken(self, name: str) -> str:
        return f"There is already a folder named '{name}' there. Choose another name."

    def copy_folder_gone(self, folder: str) -> str:
        return f"'{folder}' isn't there anymore. Choose another folder for the copy."
