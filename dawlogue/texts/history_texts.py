"""Texts about versions: naming, branches, updating, deleting and cleaning up the history."""


class HistoryTexts:
    def snapshot_not_found(self, snapshot_id: str) -> str:
        return f"Snapshot {snapshot_id} does not exist."

    # Branches without a name of their own.
    main_branch_name = "main"

    def branch_from(self, name: str) -> str:
        """`name`: a version's label, or `starting_point_in_text`."""
        return f"branch from {name}"

    branch_from_a_save = "branch from a save"  # only saves came before it

    # How messages name snapshots without a label of their own.
    save_in_text = "the save"
    starting_point_in_text = "the starting point"
    # The starting point as a name on its own, e.g. in a copy's folder name.
    starting_point_name = "Starting point"

    def save_name(self, kept_at: str) -> str:
        """A save in a folder name: `kept_at` is the local date and time, "2026-12-24 14.32"."""
        return f"save {kept_at}"

    # Version names.
    version_name_missing = "Please enter a version name."

    def version_name_too_long(self, maximum_length: int) -> str:
        return f"Version names can be at most {maximum_length} characters long."

    def version_name_taken(self, label: str) -> str:
        return f"A version named '{label}' already exists."

    # Update this version.
    no_version_to_update_yet = "There is no version to update yet: save the first one."
    no_version_to_update = "There is no version to update yet."

    def versions_saved_after(self, name: str) -> str:
        return f"Versions were saved after {name}, so its files can't change."

    def update_blocked_by_later_versions(self, label: str) -> str:
        return f"Versions were saved after {label}, so it can't change: save a new version."

    def update_blocked_by_later_saves(self, label: str) -> str:
        return f"Saves were kept after {label}, so it can't change: save a new version."

    only_a_save_can_be_named = "Only a save can be named as a version: this is a version already."
    update_blocked_on_save = "The project is on a save, not a version: save it as a new version."
    update_blocked_on_starting_point = (
        "The starting point keeps the project as it was when DAWlogue first opened it: save a new "
        "version."
    )

    def nothing_changed_since(self, name: str) -> str:
        return f"Nothing changed on disk since {name}."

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

    def kept_before_restoring_note(self, restored_name: str) -> str:
        """The note of the save (or automatic version) kept before restoring over changes not in
        a snapshot yet."""
        return f"Kept before restoring {restored_name}: changes not in a snapshot yet"
