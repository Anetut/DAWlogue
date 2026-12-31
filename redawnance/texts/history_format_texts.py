"""Texts about the history files on disk: a newer format, or a damaged record."""

from redawnance.constants import APP_NAME


class HistoryFormatTexts:
    from_newer_app = (
        f"This project's history was saved by a newer {APP_NAME}. Update the app to open it. "
        "Nothing was changed."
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
            f"This project's history folder {folder} is a link to another place, so {APP_NAME} "
            "didn't open it. Nothing was changed. Put the real folder there instead of the link."
        )

    def record_under_another_name(self, file_name: str) -> str:
        return f"The version record {file_name} holds another version's id"
