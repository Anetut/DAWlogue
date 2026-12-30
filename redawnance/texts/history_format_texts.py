"""Texts about the history files on disk: a newer format, or a damaged record."""


class HistoryFormatTexts:
    from_newer_app = (
        "This project's history was saved by a newer version of ReDAWnance. Update the app to open "
        "it; nothing in the project was changed."
    )

    def unknown_format_version(self, version: object) -> str:
        return f"Unknown history format version: {version!r}"

    state_file_not_an_object = "The history state file is damaged: not a JSON object"

    def state_file_damaged(self, error: object) -> str:
        return f"The history state file is damaged: {error!r}"

    snapshot_record_not_an_object = "A version record is damaged: not a JSON object"

    def snapshot_record_damaged(self, error: object) -> str:
        return f"A version record is damaged: {error!r}"

    def history_folder_is_a_link(self, folder: str) -> str:
        return (
            f"This project's history folder {folder} is a link to another place, so ReDAWnance "
            "didn't open it: it never reads or writes a history somewhere else. Nothing was "
            "changed. Put the folder itself there instead of the link to open the project."
        )

    def record_under_another_name(self, file_name: str) -> str:
        return f"The version record {file_name} holds another version's id"
