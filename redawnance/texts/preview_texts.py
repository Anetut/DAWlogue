"""Texts about audio previews and the file pickers."""


class PreviewTexts:
    def export_folder_unusable(self, folder: str) -> str:
        return (
            f"'{folder}' can't be the export folder. Choose a folder of its own: not the project "
            "folder, one it's inside, or one the project already uses (like Samples or Backup)."
        )

    def not_playable(self, file_name: str) -> str:
        return f"'{file_name}' isn't an audio file the app can play."

    def audio_file_gone(self, file_name: str) -> str:
        return f"'{file_name}' isn't there anymore."

    no_preview = "This version has no audio preview."

    def save_failed(self, target: str, reason: str | None) -> str:
        return f"Couldn't save the audio to '{target}': {reason}"

    # File picker filters: "Audio files (*.wav;*.mp3)".
    def audio_files_filter(self, patterns: str) -> str:
        return f"Audio files ({patterns})"

    def image_files_filter(self, patterns: str) -> str:
        return f"Images ({patterns})"
