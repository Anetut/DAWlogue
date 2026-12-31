"""Texts about files on disk: files in use, opening and showing them, the trash, unused audio."""

from redawnance.constants import APP_NAME


class FileTexts:
    def file_in_use(self, folder_name: str, file_name: str) -> str:
        return (
            f"'{folder_name}/{file_name}' can't be read because another program has it open "
            "(often your music program, right after recording or consolidating). Close the set "
            "there, then try again."
        )

    def file_unreadable(self, file_name: str, error: object) -> str:
        return f"Couldn't read '{file_name}': {error}"

    def not_enough_room(self, needed: str, free: str, left_free: str) -> str:
        return (
            f"Not enough free space on this drive: this needs {needed}, and the drive has {free} "
            f"free ({APP_NAME} always leaves {left_free}, so your set can still be saved). Nothing "
            "was copied. Free up space, or move the project to a bigger drive."
        )

    def stored_file_missing(self, short_hash: str) -> str:
        return f"A stored file ({short_hash}…) is missing from the history."

    def not_a_blob_hash(self, text: str) -> str:
        return f"The history names a stored file '{text}', which isn't a stored file's name."

    # Sets.
    def set_unreadable(self, file_name: str, error: object) -> str:
        return f"Couldn't read '{file_name}': {error}"

    def not_a_readable_set(self, daw_name: str, error: object) -> str:
        return f"This isn't a readable {daw_name} set: {error}"

    # Opening and showing files.
    xdg_open_missing = "Opening files needs xdg-open (package xdg-utils), which isn't installed."

    def no_program_for(self, file_name: str, file_suffix: str) -> str:
        return (
            f"Couldn't open '{file_name}': no program here opens {file_suffix} files. Is your "
            "music program installed?"
        )

    def cannot_open(self, name: str) -> str:
        return f"Couldn't open '{name}'."

    def cannot_show_in_finder(self, file_name: str) -> str:
        return f"Couldn't show '{file_name}' in Finder."

    # The trash.
    recycle_bin = "the Recycle Bin"  # Windows
    mac_trash = "the Trash"  # macOS
    linux_trash = "the trash"

    def move_to_trash_cancelled(self, name: str) -> str:
        return f"Nothing was deleted: moving '{name}' was cancelled."

    def cannot_move_to_trash(self, name: str, trash_name: str) -> str:
        return (
            f"Nothing was deleted: '{name}' couldn't be moved to {trash_name}. A file in it may "
            "be in use. Close other programs that use the project and try again."
        )

    # Unused audio: why nothing is offered.
    unused_audio_set_unreadable = (
        "A set in the project couldn't be read, so it isn't clear which audio it uses. To be "
        "safe, nothing is offered."
    )
    unused_audio_needs_first_snapshot = (
        "Save a first version: then these files are kept in the history too."
    )

    def unused_audio_needs_snapshot(self, name: str) -> str:
        return (
            f"Save a version first: the project changed since {name}, and these files should be "
            "in the history before they go."
        )
