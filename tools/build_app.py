"""Build the app people install.

    python -m tools.build_app

1. Makes a clean build environment (build/venv) from python.org's Python, with only the app's
   own packages and PyInstaller: the app then ships nothing from the development environment.
2. Builds the frontend and regenerates THIRD_PARTY_NOTICES.md from that build environment.
3. Packages everything with PyInstaller (packaging/redawnance.spec) into dist/ReDAWnance/ and adds
   the license, privacy and notice files. On Linux the notices then also name the system's GTK
   libraries PyInstaller bundled (tools/linux_library_notices.py).
4. On Windows, makes the installer dist/ReDAWnance-<version>-Setup.exe with Inno Setup
   (packaging/redawnance.iss), which also installs Microsoft Edge WebView2 where it is missing.

Signing: set REDAWNANCE_SIGN_COMMAND to a signing command with $f for the file, for example
`signtool sign /fd SHA256 /a /tr http://timestamp.digicert.com /td SHA256 $f`, and both the app
and its installer are signed. Without it they are not, and Windows warns before the first start.
"""

import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
FRONTEND_FOLDER = REPOSITORY_ROOT / "frontend"
BUILD_FOLDER = REPOSITORY_ROOT / "build"
BUILD_ENVIRONMENT = BUILD_FOLDER / "venv"
DIST_FOLDER = REPOSITORY_ROOT / "dist"
APP_FOLDER = DIST_FOLDER / "ReDAWnance"
SPEC_FILE = REPOSITORY_ROOT / "packaging" / "redawnance.spec"
INSTALLER_SCRIPT = REPOSITORY_ROOT / "packaging" / "redawnance.iss"
DOCUMENTS_SHIPPED_WITH_APP = ("LICENSE", "EULA.md", "PRIVACY.md", "THIRD_PARTY_NOTICES.md")
# Microsoft's small WebView2 installer; it downloads the runtime when it runs.
WEBVIEW2_INSTALLER_URL = "https://go.microsoft.com/fwlink/p/?LinkId=2124703"
WEBVIEW2_INSTALLER = BUILD_FOLDER / "MicrosoftEdgeWebview2Setup.exe"
INNO_SETUP_COMPILERS = (
    Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Inno Setup 6" / "ISCC.exe",
    Path(os.environ.get("PROGRAMFILES(X86)", "")) / "Inno Setup 6" / "ISCC.exe",
    Path(os.environ.get("PROGRAMFILES", "")) / "Inno Setup 6" / "ISCC.exe",
)


def main() -> None:
    build_python = prepare_build_environment(find_base_python())
    _run(["npm", "run", "build"], cwd=FRONTEND_FOLDER)
    _run([str(build_python), "-m", "tools.third_party_notices"])
    package_app(build_python)
    if sys.platform == "win32":
        installer = make_windows_installer(app_version())
        print(f"Built {installer}")
    else:
        print(f"Built {APP_FOLDER}")


def find_base_python() -> Path:
    """python.org's Python 3.13 (or REDAWNANCE_BUILD_PYTHON); never Anaconda's."""
    configured = os.environ.get("REDAWNANCE_BUILD_PYTHON")
    if configured:
        python = Path(configured)
    elif sys.platform == "win32":
        python = (
            Path(os.environ["LOCALAPPDATA"]) / "Programs" / "Python" / "Python313" / "python.exe"
        )
    else:
        python = Path(shutil.which("python3.13") or "python3.13")
    if not python.exists():
        sys.exit(
            f"No Python for building at {python}. Install Python 3.13 from python.org "
            "(Windows: winget install Python.Python.3.13 --scope user), "
            "or set REDAWNANCE_BUILD_PYTHON."
        )
    base_prefix = _output([str(python), "-c", "import sys; print(sys.base_prefix)"])
    if (Path(base_prefix) / "conda-meta").exists():
        sys.exit(f"{python} is an Anaconda Python; build with python.org's Python instead.")
    return python


def prepare_build_environment(base_python: Path) -> Path:
    """build/venv with only the app's packages and PyInstaller; returns its python."""
    if not BUILD_ENVIRONMENT.exists():
        _run([str(base_python), "-m", "venv", str(BUILD_ENVIRONMENT)])
    scripts = "Scripts" if sys.platform == "win32" else "bin"
    build_python = (
        BUILD_ENVIRONMENT / scripts / ("python.exe" if sys.platform == "win32" else "python")
    )
    _run(
        [
            str(build_python),
            "-m",
            "pip",
            "install",
            "--quiet",
            "--upgrade",
            "-r",
            str(REPOSITORY_ROOT / "requirements.txt"),
            "pyinstaller",
            "-c",
            str(REPOSITORY_ROOT / "constraints.txt"),  # the versions the checks ran with
        ]
    )
    return build_python


def package_app(build_python: Path) -> None:
    _run(
        [
            str(build_python),
            "-m",
            "PyInstaller",
            str(SPEC_FILE),
            "--noconfirm",
            "--clean",
            "--distpath",
            str(DIST_FOLDER),
            "--workpath",
            str(BUILD_FOLDER / "pyinstaller"),
        ]
    )
    for name in DOCUMENTS_SHIPPED_WITH_APP:
        shutil.copy2(REPOSITORY_ROOT / name, APP_FOLDER / name)
    if sys.platform.startswith("linux"):  # the system's GTK libraries went in: name them too
        _run([str(build_python), "-m", "tools.linux_library_notices", str(APP_FOLDER)])
    sign_command = os.environ.get("REDAWNANCE_SIGN_COMMAND")
    if sign_command:
        _run_shell(sign_command.replace("$f", f'"{APP_FOLDER / "ReDAWnance.exe"}"'))


def make_windows_installer(version: str) -> Path:
    compiler = next((path for path in INNO_SETUP_COMPILERS if path.is_file()), None)
    if compiler is None:
        sys.exit("Inno Setup 6 is not installed: winget install JRSoftware.InnoSetup --scope user")
    if not WEBVIEW2_INSTALLER.exists():
        print(f"Downloading {WEBVIEW2_INSTALLER.name}", flush=True)
        urllib.request.urlretrieve(WEBVIEW2_INSTALLER_URL, WEBVIEW2_INSTALLER)
    command = [
        str(compiler),
        "/Q",
        f"/DAppVersion={version}",
        f"/DRepositoryRoot={REPOSITORY_ROOT}",
        f"/DAppFolder={APP_FOLDER}",
        f"/DWebView2Installer={WEBVIEW2_INSTALLER}",
    ]
    sign_command = os.environ.get("REDAWNANCE_SIGN_COMMAND")
    if sign_command:
        command += ["/DSignCommand", f"/Sredawnance={sign_command}"]
    _run([*command, str(INSTALLER_SCRIPT)])
    return DIST_FOLDER / f"ReDAWnance-{version}-Setup.exe"


def app_version() -> str:
    text = (REPOSITORY_ROOT / "redawnance" / "__init__.py").read_text(encoding="utf-8")
    match = re.search(r'__version__ = "([^"]+)"', text)
    if match is None:
        sys.exit("No __version__ in redawnance/__init__.py")
    return match.group(1)


def _run(command: list[str], cwd: Path = REPOSITORY_ROOT) -> None:
    print(f"> {' '.join(command)}", flush=True)
    # npm is a .cmd script on Windows, which only the shell can start.
    is_npm_on_windows = sys.platform == "win32" and command[0] == "npm"
    subprocess.run(command, cwd=cwd, check=True, shell=is_npm_on_windows)


def _run_shell(command: str) -> None:
    print(f"> {command}", flush=True)
    subprocess.run(command, cwd=REPOSITORY_ROOT, check=True, shell=True)


def _output(command: list[str]) -> str:
    return subprocess.run(command, capture_output=True, text=True, check=True).stdout.strip()


if __name__ == "__main__":
    main()
