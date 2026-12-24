"""Texts about versions: naming, branches, updating, deleting and cleaning up the history."""


class HistoryTexts:
    def snapshot_not_found(self, snapshot_id: str) -> str:
        return f"Snapshot {snapshot_id} does not exist."

    # Branches without a name of their own.
    main_branch_name = "main"

    def branch_from(self, label: str) -> str:
        return f"branch from {label}"

    # Version names.
    version_name_missing = "Please enter a version name."

    def version_name_too_long(self, maximum_length: int) -> str:
        return f"Version names can be at most {maximum_length} characters long."

    def version_name_taken(self, label: str) -> str:
        return f"A version named '{label}' already exists."

    # Update this version.
    no_version_to_update_yet = "There is no version to update yet: save the first one."
    no_version_to_update = "There is no version to update yet."

    def versions_saved_after(self, label: str) -> str:
        return f"Versions were saved after {label}, so its files can't change."

    def update_blocked_by_later_versions(self, label: str) -> str:
        return f"Versions were saved after {label}, so it can't change: save a new version."

    def nothing_changed_since(self, label: str) -> str:
        return f"Nothing changed on disk since {label}."

    def not_updated(self, label: str) -> str:
        return f"{label} was not updated, so there is nothing to undo."

    # Deleting and cleaning up.
    current_version_cannot_be_deleted = (
        "That is the version your project is on, so it can't be deleted. Restore another version "
        "first."
    )
    current_version_among_them = (
        "One of them is the version your project is on, so it can't be deleted. Restore another "
        "version first."
    )
    cleanup_blocked = (
        "Nothing was removed: some versions could not be read, and they may still need stored "
        "files."
    )

    def automatic_snapshot_note(self, restored_label: str) -> str:
        """The note of the snapshot kept before restoring over changes not in a snapshot yet."""
        return (
            f"Automatic snapshot before restoring {restored_label}: changes not in a snapshot yet"
        )
