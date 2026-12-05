import subprocess
from pathlib import Path

import pytest

from tools.check_version_bump import (
    VERSION_FILE,
    Bump,
    bumped,
    check_commit,
    check_range,
    parse_version,
    required_bump,
)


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


class GitRepository:
    """A throwaway git repository to run the range checks against."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.git("init", "--quiet")

    def git(self, *arguments: str) -> str:
        identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
        result = subprocess.run(
            ["git", *identity, *arguments],
            cwd=self.folder,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()

    def commit(self, subject: str, version: str, amend: bool = False) -> str:
        version_file = self.folder / VERSION_FILE
        version_file.parent.mkdir(parents=True, exist_ok=True)
        version_file.write_text(f'__version__ = "{version}"\n')
        self.git("add", "--all")
        self.git(
            "commit", "--quiet", "--allow-empty", "-m", subject, *(["--amend"] if amend else [])
        )
        return self.git("rev-parse", "HEAD")


@pytest.fixture
def repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> GitRepository:
    monkeypatch.chdir(tmp_path)
    repository = GitRepository(tmp_path)
    repository.commit("chore: start", "0.1.0")
    return repository


def problems(base: str | None, head: str) -> list[str | None]:
    return [check.problem for check in check_range(base, head)]


def test_an_amended_commit_is_checked_against_its_parent(repository: GitRepository) -> None:
    replaced = repository.commit("feat: idea", "0.2.0")
    amended = repository.commit("feat: idea, with docs", "0.2.0", amend=True)
    assert problems(replaced, amended) == [None]


def test_an_amend_that_breaks_the_version_still_fails(repository: GitRepository) -> None:
    replaced = repository.commit("feat: idea", "0.2.0")
    amended = repository.commit("feat: idea", "0.2.1", amend=True)
    [problem] = problems(replaced, amended)
    assert problem is not None
    assert "needs version 0.2.0" in problem


def test_a_replaced_commit_ci_could_not_fetch_means_checking_the_newest_only(
    repository: GitRepository,
) -> None:
    head = repository.commit("feat: idea", "0.2.0")
    assert problems("0123456789abcdef0123456789abcdef01234567", head) == [None]


def test_every_new_commit_needs_its_own_bump(repository: GitRepository) -> None:
    base = repository.git("rev-parse", "HEAD")
    repository.commit("feat: one", "0.2.0")
    head = repository.commit("feat: two", "0.2.0")
    assert problems(base, head)[1] is not None
