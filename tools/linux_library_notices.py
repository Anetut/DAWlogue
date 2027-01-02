"""Add the system libraries the Linux app bundles to its THIRD_PARTY_NOTICES.md.

    python -m tools.linux_library_notices dist/ReDAWnance

On Linux the window uses the system's GTK, WebKitGTK and their Python bindings (PyGObject), from
the distribution's packages, not from pip. PyInstaller copies those shared libraries and GObject
typelibs into the app, so tools/third_party_notices.py, which walks pip packages, never sees them.
Most are under the LGPL, which asks for each to be named with its license in what is shipped.

Run by tools/build_app.py on Linux, after PyInstaller: only then is it known which libraries went
in. Each bundled file is traced back to the Debian package that installed it (`dpkg -S`), and each
package is listed with its version, the files taken from it and its copyright file, as Debian
ships it in /usr/share/doc/<package>/copyright. A file no package owns (one a pip package brought
along) is left to the pip notices.
"""

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

NOTICES_FILE_NAME = "THIRD_PARTY_NOTICES.md"
_DOC_FOLDER = Path("/usr/share/doc")
_INTRO = (
    "The Linux app includes these libraries from the system it was built on, as its "
    "distribution packaged them. Each is under its own license, most of them the GNU Lesser "
    "General Public License (LGPL); the text of each package's license follows its name. Their "
    "source code is available from the distribution's package archive under the same names and "
    "versions."
)


@dataclass(frozen=True, slots=True)
class SystemPackage:
    name: str
    version: str
    files: tuple[str, ...]  # the bundled file names it provided
    copyright_text: str | None  # None: the package ships no copyright file


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m tools.linux_library_notices <the packaged app's folder>")
    app_folder = Path(sys.argv[1])
    packages = system_packages(bundled_library_names(app_folder))
    with (app_folder / NOTICES_FILE_NAME).open("a", encoding="utf-8", newline="\n") as notices:
        notices.write(render(packages))
    print(f"Added {len(packages)} system packages to {app_folder / NOTICES_FILE_NAME}")


def bundled_library_names(app_folder: Path) -> list[str]:
    """The names of the shared libraries and GObject typelibs inside the packaged app."""
    names = {
        path.name
        for path in app_folder.rglob("*")
        if path.is_file() and (".so" in path.suffixes or path.suffix == ".typelib")
    }
    return sorted(names)


def system_packages(file_names: list[str]) -> list[SystemPackage]:
    """The Debian packages those files came from, in name order."""
    files_by_package: dict[str, list[str]] = {}
    for package, file_name in _owners(file_names):
        files_by_package.setdefault(package, []).append(file_name)
    versions = _versions(list(files_by_package))
    return [
        SystemPackage(
            name=package,
            version=versions.get(package, "unknown"),
            files=tuple(sorted(set(files))),
            copyright_text=_copyright_text(package),
        )
        for package, files in sorted(files_by_package.items())
    ]


def render(packages: list[SystemPackage]) -> str:
    if not packages:
        return ""
    lines = ["", "## System libraries (Linux)", "", _INTRO]
    for package in packages:
        lines += ["", f"### {package.name} {package.version}", ""]
        lines += [f"Bundled: {', '.join(package.files)}"]
        if package.copyright_text is None:
            lines += ["", f"The package ships no copyright file; see its page for {package.name}."]
        else:
            lines += ["", "```", package.copyright_text, "```"]
    return "\n".join(lines) + "\n"


def _owners(file_names: list[str]) -> list[tuple[str, str]]:
    """(package, file name) for each file a package installed; `dpkg -S` matches the pattern
    anywhere in a path, so only an exact file name counts."""
    if not file_names:
        return []
    patterns = [f"*/{name}" for name in file_names]
    # Exit status 1 when some patterns match nothing (files pip packages brought): expected.
    result = subprocess.run(["dpkg", "-S", *patterns], capture_output=True, text=True)
    wanted = set(file_names)
    owners = []
    for line in result.stdout.splitlines():
        packages, _, path = line.partition(": ")
        name = Path(path.strip()).name
        if name not in wanted:
            continue
        for package in packages.split(", "):  # a file some packages share: "a, b: /path"
            owners.append((package.split(":")[0], name))  # without the architecture
    return owners


def _versions(packages: list[str]) -> dict[str, str]:
    if not packages:
        return {}
    result = subprocess.run(
        ["dpkg-query", "-W", "-f=${Package} ${Version}\\n", *packages],
        capture_output=True,
        text=True,
    )
    versions = {}
    for line in result.stdout.splitlines():
        name, _, version = line.partition(" ")
        versions[name] = version
    return versions


def _copyright_text(package: str) -> str | None:
    copyright_file = _DOC_FOLDER / package / "copyright"
    try:
        return copyright_file.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return None


if __name__ == "__main__":
    main()
