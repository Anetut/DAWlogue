"""Texts of a problem report: the report file and the email that goes with it."""

from redawnance.constants import APP_NAME


class ProblemReportTexts:
    email_prompt = "What did you do, and what went wrong?"

    def email_subject(self, app_name: str, version: str) -> str:
        return f"{app_name} {version} problem report"

    def attach_report(self, report_file_name: str) -> str:
        return (
            f"Please attach {report_file_name}, the report {APP_NAME} just saved (it's selected in "
            "the folder that opened)."
        )

    shortened_description_end = "… (the full text is in the report file)"

    def unknown_email_service(self, service: str) -> str:
        return f"Unknown way to write an email: '{service}'."

    def screenshot_missing(self, file_name: str) -> str:
        return f"Couldn't find the screenshot '{file_name}'. Add it again."

    # The setup described in the report and the email.
    def system(self, platform: str) -> str:
        return f"System: {platform}"

    def set_saved_with(self, saved_with: str) -> str:
        return f"Set saved with: {saved_with}"

    # The report file's details.txt.
    nothing_written = "(nothing written)"

    def details(self, setup: str, made_at: str, written: str) -> str:
        return f"{setup}\nReport made: {made_at}\n\nWhat happened:\n{written}\n"
