"""Check that every commit changes the app version the way its commit type requires.

Commit subjects follow `type(scope): message`. The version lives in ableton_vcs/__init__.py:

    feat               next minor version   0.5.0 → 0.6.0
    fix, perf          next patch version   0.6.0 → 0.6.1
    type! (breaking)   next major version   1.4.2 → 2.0.0  (before 1.0: next minor)
    anything else      unchanged            docs, chore, refactor, test, ci, build, style, revert

Usage: python -m tools.check_version_bump <base> <head>
Checks every commit after <base> up to <head>. A <base> of all zeros (a newly pushed branch) or
missing means: check only <head>.

Amending and force-pushing is fine: <base> is then the replaced commit, and the commits after it
are the rewritten ones, each checked against its parent. If <base> is not in this clone at all
(CI could not fetch it), only <head> is checked.
"""

import re
import subprocess
import sys
from dataclasses import dataclass
from enum import Enum

VERSION_FILE = "ableton_vcs/__init__.py"
_VERSION_PATTERN = re.compile(r'^__version__ = "(\d+)\.(\d+)\.(\d+)"$', re.MULTILINE)
_SUBJECT_PATTERN = re.compile(r"^(?P<type>[a-z]+)(?:\([\w./-]+\))?(?P<breaking>!)?: \S")
_ALLOWED_TYPES = frozenset(
    {"feat", "fix", "perf", "refactor", "docs", "chore", "test", "ci", "build", "style", "revert"}
)
_NO_COMMIT = "0" * 40

Version = tuple[int, int, int]


class Bump(Enum):
    MAJOR = "major"
    MINOR = "minor"
    PATCH = "patch"
    NONE = "none"


@dataclass(frozen=True, slots=True)
class CommitCheck:
    commit: str
    subject: str
    problem: str | None  # None when the commit is fine


def required_bump(subject: str) -> Bump:
    """The version change a commit subject asks for; ValueError if it isn't `type(scope): …`."""
    match = _SUBJECT_PATTERN.match(subject)
    if match is None or match["type"] not in _ALLOWED_TYPES:
        allowed = ", ".join(sorted(_ALLOWED_TYPES))
        raise ValueError(
            f"subject must look like `type(scope): message` with type one of {allowed}"
        )
    if match["breaking"]:
        return Bump.MAJOR
    if match["type"] == "feat":
        return Bump.MINOR
    if match["type"] in {"fix", "perf"}:
        return Bump.PATCH
    return Bump.NONE


def bumped(version: Version, bump: Bump) -> Version:
    major, minor, patch = version
    if bump is Bump.MAJOR and major == 0:
        bump = Bump.MINOR  # SemVer: before 1.0, breaking changes only raise the minor number
    match bump:
        case Bump.MAJOR:
            return (major + 1, 0, 0)
        case Bump.MINOR:
            return (major, minor + 1, 0)
        case Bump.PATCH:
            return (major, minor, patch + 1)
        case Bump.NONE:
            return version


def parse_version(file_content: str) -> Version | None:
    match = _VERSION_PATTERN.search(file_content)
    if match is None:
        return None
    return (int(match[1]), int(match[2]), int(match[3]))


def check_commit(subject: str, old_version: Version, new_version: Version) -> str | None:
    """None if the version change fits the commit type, otherwise what is wrong."""
    try:
        bump = required_bump(subject)
    except ValueError as error:
        return str(error)
    expected = bumped(old_version, bump)
    if new_version == expected:
        return None
    return (
        f"a '{bump.value}' change needs version {_format(expected)} "
        f"(was {_format(old_version)}, now {_format(new_version)})"
    )


def check_range(base: str | None, head: str) -> list[CommitCheck]:
    return [_check_one(commit) for commit in _commits_to_check(base, head)]


def _check_one(commit: str) -> CommitCheck:
    subject = _git("log", "-1", "--format=%s", commit)
    old_version = _version_at(f"{commit}^")
    new_version = _version_at(commit)
    if subject.startswith("Merge ") or old_version is None or new_version is None:
        return CommitCheck(commit, subject, None)  # merges and the very first commits
    return CommitCheck(commit, subject, check_commit(subject, old_version, new_version))


def _commits_to_check(base: str | None, head: str) -> list[str]:
    if base is None or base == _NO_COMMIT or not _is_known_commit(base):
        return [_git("rev-parse", head)]
    return _git("rev-list", "--reverse", f"{base}..{head}").split()


def _is_known_commit(revision: str) -> bool:
    try:
        _git("cat-file", "-e", f"{revision}^{{commit}}")
    except subprocess.CalledProcessError:
        return False
    return True


def _version_at(revision: str) -> Version | None:
    try:
        return parse_version(_git("show", f"{revision}:{VERSION_FILE}"))
    except subprocess.CalledProcessError:
        return None  # no parent commit, or the file did not exist yet


def _git(*arguments: str) -> str:
    result = subprocess.run(
        ["git", *arguments], capture_output=True, text=True, encoding="utf-8", check=True
    )
    return result.stdout.strip()


def _format(version: Version) -> str:
    return ".".join(str(part) for part in version)


def main(arguments: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]  # "→" on Windows consoles
    if len(arguments) not in {1, 2}:
        print(__doc__)
        return 2
    base, head = (None, arguments[0]) if len(arguments) == 1 else (arguments[0], arguments[1])
    checks = check_range(base, head)
    for check in checks:
        status = "ok  " if check.problem is None else "FAIL"
        print(f"{status} {check.commit[:7]} {check.subject}")
        if check.problem:
            print(f"     → {check.problem}")
    return 1 if any(check.problem for check in checks) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
