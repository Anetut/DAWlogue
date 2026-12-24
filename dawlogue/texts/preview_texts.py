"""Texts about audio previews and the file pickers."""


class PreviewTexts:
    def not_playable(self, file_name: str) -> str:
        return f"'{file_name}' is not an audio file the app can play."

    def audio_file_gone(self, file_name: str) -> str:
        return f"The audio file '{file_name}' no longer exists."

    no_preview = "This snapshot has no audio preview."

    def save_failed(self, target: str, reason: str | None) -> str:
        return f"Could not save the audio file to '{target}': {reason}"

    # File picker filters: "Audio files (*.wav;*.mp3)".
    def audio_files_filter(self, patterns: str) -> str:
        return f"Audio files ({patterns})"

    def image_files_filter(self, patterns: str) -> str:
        return f"Images ({patterns})"
