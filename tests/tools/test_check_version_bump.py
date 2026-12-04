import pytest

from tools.check_version_bump import Bump, bumped, check_commit, parse_version, required_bump


@pytest.mark.parametrize(
    ("subject", "expected"),
    [
        ("feat(als): describe notes", Bump.MINOR),
        ("fix(core): tell apart tracks", Bump.PATCH),
        ("perf(storage): hash files faster", Bump.PATCH),
        ("feat(api)!: rename every method", Bump.MAJOR),
        ("docs: list Ableton features", Bump.NONE),
        ("chore(frontend): replace the Vite setup", Bump.NONE),
        ("refactor(als): group parts", Bump.NONE),
    ],
)
def test_commit_type_decides_the_bump(subject: str, expected: Bump) -> None:
    assert required_bump(subject) is expected


@pytest.mark.parametrize(
    "subject",
    [
        pytest.param("Added a button", id="no type"),
        pytest.param("feature(app): add a button", id="unknown type"),
        pytest.param("feat(app):add a button", id="no space after colon"),
        pytest.param("feat(app): ", id="empty message"),
    ],
)
def test_subject_must_follow_the_commit_format(subject: str) -> None:
    with pytest.raises(ValueError, match="type\\(scope\\): message"):
        required_bump(subject)


@pytest.mark.parametrize(
    ("version", "bump", "expected"),
    [
        ((0, 5, 0), Bump.MINOR, (0, 6, 0)),
        ((0, 6, 0), Bump.PATCH, (0, 6, 1)),
        ((0, 6, 1), Bump.MINOR, (0, 7, 0)),
        ((0, 6, 1), Bump.MAJOR, (0, 7, 0)),  # before 1.0 breaking changes raise the minor
        ((1, 4, 2), Bump.MAJOR, (2, 0, 0)),
        ((1, 4, 2), Bump.NONE, (1, 4, 2)),
    ],
)
def test_bumped_version(
    version: tuple[int, int, int], bump: Bump, expected: tuple[int, int, int]
) -> None:
    assert bumped(version, bump) == expected


def test_reads_the_version_from_the_package_file() -> None:
    content = '"""Ableton VCS."""\n\n__version__ = "0.6.1"\n'
    assert parse_version(content) == (0, 6, 1)
    assert parse_version("no version here") is None


def test_fitting_version_change_passes() -> None:
    assert check_commit("feat(app): open projects", (0, 6, 1), (0, 7, 0)) is None
    assert check_commit("docs: explain the tree", (0, 7, 0), (0, 7, 0)) is None


def test_missing_or_wrong_bump_is_explained() -> None:
    assert check_commit("feat(app): open projects", (0, 6, 1), (0, 6, 1)) == (
        "a 'minor' change needs version 0.7.0 (was 0.6.1, now 0.6.1)"
    )
    assert check_commit("docs: explain the tree", (0, 7, 0), (0, 7, 1)) == (
        "a 'none' change needs version 0.7.0 (was 0.7.0, now 0.7.1)"
    )
