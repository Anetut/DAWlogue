import pytest

from redawnance.core.home_folder_redaction import HomeFolderRedaction

WINDOWS_HOME = r"C:\Users\ann"


@pytest.mark.parametrize(
    ("text", "redacted"),
    [
        pytest.param(
            r"open_project(folder='C:\Users\ann\Music\Song')",
            r"open_project(folder='~\Music\Song')",
            id="as written",
        ),
        pytest.param("C:/Users/ann/Music/Song", "~/Music/Song", id="forward slashes"),
        pytest.param(r"folder='C:\\Users\\ann\\Music'", r"folder='~\\Music'", id="doubled by repr"),
        pytest.param(r"c:\users\ANN\Music", r"~\Music", id="another letter case"),
        pytest.param(r"home is C:\Users\ann", "home is ~", id="the folder itself"),
    ],
)
def test_the_home_folder_is_shown_as_a_tilde(text: str, redacted: str) -> None:
    assert HomeFolderRedaction(WINDOWS_HOME, ignores_case=True).redact(text) == redacted


def test_another_users_folder_that_starts_the_same_is_left_alone() -> None:
    redaction = HomeFolderRedaction("/home/ann", ignores_case=False)
    assert (
        redaction.redact("/home/anna/Music and /home/ann/Music") == "/home/anna/Music and ~/Music"
    )


def test_letter_case_counts_where_paths_care_about_it() -> None:
    redaction = HomeFolderRedaction("/Users/ann", ignores_case=False)
    assert redaction.redact("/Users/ANN/Music") == "/Users/ANN/Music"


@pytest.mark.parametrize(
    "home",
    [
        pytest.param("/", id="root"),
        pytest.param("", id="none"),
        pytest.param("C:\\", id="a drive's root"),
        pytest.param("C:", id="a drive"),
        pytest.param("C:/", id="a drive's root with a slash"),
        pytest.param(r"\\server\share", id="a network share's root"),
    ],
)
def test_a_home_folder_that_would_hit_every_path_hides_nothing(home: str) -> None:
    for path in ("/etc/hosts", r"C:\Program Files\Ableton", r"\\server\share\Music"):
        assert HomeFolderRedaction(home, ignores_case=True).redact(path) == path
