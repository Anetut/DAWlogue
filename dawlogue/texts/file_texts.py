"""Texts about files on disk: files in use, opening and showing them, the trash, unused audio."""


class FileTexts:
    def file_in_use(self, folder_name: str, file_name: str) -> str:
        return (
            f"'{folder_name}/{file_name}' can't be read: another program has it open, often the "
            "music program right after recording or consolidating. Close the set there (or switch "
            "to another one), then try again."
        )

    def file_unreadable(self, file_name: str, error: object) -> str:
        return f"Could not read '{file_name}': {error}"

    def not_enough_room(self, needed: str, free: str, left_free: str) -> str:
        return (
            f"There isn't enough free space on this drive: keeping this needs {needed}, and the "
            f"drive has {free} free (DAWlogue always leaves {left_free}, so Live can still save "
            "your set). Nothing was copied. Make room, or move the project to a drive with more "
            "space."
        )

    def stored_file_missing(self, short_hash: str) -> str:
        return f"Stored file {short_hash}… is missing from the history."

    def not_a_blob_hash(self, text: str) -> str:
        return f"The history names a stored file as '{text}', which is not a stored file's name."

    # Sets.
    def set_unreadable(self, file_name: str, error: object) -> str:
        return f"Could not read '{file_name}': {error}"

    def not_a_readable_set(self, daw_name: str, error: object) -> str:
        return f"This is not a readable {daw_name} Set: {error}"

    # Opening and showing files.
    xdg_open_missing = "Opening files needs xdg-open, which is not installed (package xdg-utils)."

    def no_program_for(self, file_name: str, file_suffix: str) -> str:
        return (
            f"Could not open '{file_name}': no program on this computer is set up to open "
            f"{file_suffix} files. Is the music program installed?"
        )

    def cannot_open(self, name: str) -> str:
        return f"Could not open '{name}'."

    def cannot_show_in_finder(self, file_name: str) -> str:
        return f"Could not show '{file_name}' in Finder."

    # The trash.
    recycle_bin = "the Recycle Bin"  # Windows
    mac_trash = "the Trash"  # macOS
    linux_trash = "the trash"

    def move_to_trash_cancelled(self, name: str) -> str:
        return f"Nothing was deleted: moving '{name}' was cancelled."

    def cannot_move_to_trash(self, name: str, trash_name: str) -> str:
        return (
            f"Nothing was deleted: '{name}' could not be moved to {trash_name}. A file in it may "
            "be in use; close other programs that use the project and try again."
        )

    # Unused audio: why nothing is offered.
    unused_audio_set_unreadable = (
        "A set in the project folder could not be read, so it is not known which audio it uses. "
        "Nothing is offered, so that no file a set needs is moved."
    )
    unused_audio_needs_first_snapshot = (
        "Save a first snapshot first: then these files are also kept in the history."
    )

    def unused_audio_needs_snapshot(self, name: str) -> str:
        return (
            f"Save a snapshot first: the project folder changed since {name}, and these files "
            "should also be kept in the history before they go."
        )
