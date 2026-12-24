# <img src="frontend/public/icon.svg" alt="" width="36" align="absmiddle"> DAWlogue

Version control for Ableton Live projects. Every save in Live is kept by itself; name the moments that matter as versions, browse your project's history as a tree, and roll back to any version. Everything stays local; samples are stored only once.

## See it in action

A song grows from a drum groove to two piano ideas on their own branches. Each version can be listened to, restored or opened as a copy (2:40, with sound):

https://github.com/user-attachments/assets/88e07f41-9516-4fad-a4ac-6224b5b768f5

<br>

The history tree with its branches, and a version selected: what changed, in words, and the buttons to restore it or open it as a copy.

![A version selected: the history tree with its branches, and what changed in words, with the buttons to restore it or open it as a copy](docs/images/version-details.png)

## Requirements
- Windows 10/11 or macOS, where Ableton Live runs. The window uses the system's own web view: Edge WebView2 on Windows, WebKit on macOS.
- Python 3.13+
- Node.js 22.22+ or 24.15+ (only for building the Angular frontend)

There is no Linux build, because Ableton Live has no Linux version. The code still runs on Linux from source (with WebKitGTK, see below) and is tested there, ready for a DAW that runs on Linux; **Open in Ableton** then only works if a program (for example Live under Wine) is set up to open `.als` files.

## Setup
Windows:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
cd frontend && npm install && npm run build
```

macOS:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cd frontend && npm install && npm run build
```

Linux (Ubuntu 25.04+ or Debian 13+, which come with Python 3.13; other distributions have the same packages under similar names). The window needs WebKitGTK from the system, so the virtual environment must see the system's Python packages:
```
sudo apt install python3-venv python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.1 gstreamer1.0-plugins-good gstreamer1.0-libav xdg-utils
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cd frontend && npm install && npm run build
```
The GStreamer packages play the audio previews; `xdg-utils` opens sets and the log folder.

## Run
```
python -m dawlogue
```

## Using it
1. Open your Ableton project folder in the app. The first time, its history starts with the project as it is: the **Starting point**.
2. Save your set in Ableton as usual: each save is kept by itself and appears in the tree. Name the moments that matter with **Save snapshot**. Each save and version lists what changed, such as tempo, tracks, devices and notes.
3. Restore any version, or open it as a copy next to your project. Every new idea after a restore becomes its own branch.
4. Attach an exported mix to a version to listen to it later.

The full guide, including where the log file is and how to report a problem: [docs/USER_GUIDE.md](docs/USER_GUIDE.md). The app shows the same guide under **⋮ › How to use DAWlogue**.

## Development (live-reloading frontend)
```
cd frontend && npm run dev          # terminal 1
python -m dawlogue --dev         # terminal 2 (also enables the web inspector)
```

The app icon is `frontend/public/icon.svg`. After changing it, run `python -m tools.render_icons` (on Windows) to redraw the window icons in `dawlogue/desktop/icons/`.

## Build the app
To build the app people install, run this on the system you build for (Windows builds Windows, a Mac builds macOS):
```
python -m tools.build_app
```
It needs python.org's Python 3.13, never Anaconda's (Windows: `winget install Python.Python.3.13 --scope user`), and on Windows Inno Setup 6 (`winget install JRSoftware.InnoSetup --scope user`). Only the person building needs these; people installing DAWlogue just run the setup file.

The script makes a clean build environment in `build/venv` with only the app's packages, builds the frontend, regenerates `THIRD_PARTY_NOTICES.md` from that environment and packages everything with PyInstaller (`packaging/dawlogue.spec`) into `dist/DAWlogue/`. On Windows it then makes `dist/DAWlogue-<version>-Setup.exe` with Inno Setup (`packaging/dawlogue.iss`). The installer shows the license agreement, installs for the current user without administrator rights, adds a Start-menu entry and an uninstaller (which asks whether to remove the app's settings and logs too, never the projects' history), and installs Microsoft Edge WebView2 where it is missing (some Windows 10 machines).

Without a code-signing certificate, Windows warns before the first start ("Windows protected your PC" › **More info** › **Run anyway**). With one, set `DAWLOGUE_SIGN_COMMAND` to its signing command, with `$f` for the file (for example `signtool sign /fd SHA256 /a /tr http://timestamp.digicert.com /td SHA256 $f`), and the build signs the app and its installer.

## Test and check
Python (from the repository root, with the virtual environment active):
```
pytest                              # all tests
pytest tests/core -v                # one folder, listing every test by name
pytest -k label                     # only tests whose name contains "label"
ruff format . && ruff check .       # format and lint
mypy                                # strict type checking (app code and tests)
```

Frontend (inside `frontend/`):
```
npm run check                       # ESLint + Prettier check + tests + build (type-checks templates)
npm test                            # tests only (Vitest, via the Angular CLI)
npm run format                      # fix formatting
```

Tests live in `tests/`, which mirrors the package: `tests/core/test_version_label.py` tests `dawlogue/core/version_label.py`. They use pytest with plain `assert` statements; helpers that build test data are in `tests/builders/`. Besides sets built in code, `tests/fixtures/live_12_project/` holds four saves of a small project that Ableton Live 12 really wrote, with its samples, so the tests also read, snapshot and restore real sets (`tests/builders/live_12_project.py` lists what changed in each save). Any warning raised during the tests counts as a failure. Frontend tests follow the Angular convention and sit next to the code they test (`header-bar.spec.ts` next to `header-bar.ts`).

GitHub runs all of these checks on every push (`.github/workflows/checks.yml`), the Python ones on Windows, macOS and Linux, together with a version check: a `feat` commit must raise the minor version in `dawlogue/__init__.py`, a `fix` the patch version, and other commit types must leave it unchanged. Run it locally with `python -m tools.check_version_bump origin/main HEAD`.

## How it works
Snapshots are kept in a hidden `.dawlogue/` folder inside your project. While the app is open, a background check notices each save in Live and keeps it as a save: a snapshot without a name, shown folded between the versions. Every file is stored once by its content hash, so unchanged samples cost no extra disk space between versions.

- How to use the app, step by step: [docs/USER_GUIDE.md](docs/USER_GUIDE.md)
- How the code is organised, with diagrams: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- Which Ableton changes the summary can describe: [docs/ABLETON_FEATURES.md](docs/ABLETON_FEATURES.md)
- How to test the app by hand, flow by flow: [docs/TESTING.md](docs/TESTING.md)

## License
All rights reserved. You may not use, copy, modify or distribute this code without written permission. See [LICENSE](LICENSE).

The released app may be installed and used under the [End-User License Agreement](EULA.md). What it stores and where (it sends nothing anywhere): [privacy notice](PRIVACY.md). The app shows the license agreement, the privacy notice and the third-party notices under **⋮ › License and privacy**. It includes open-source components under their own licenses: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for the Python side (regenerate it with `python -m tools.third_party_notices` on each system before packaging), and `dawlogue/web/3rdpartylicenses.txt`, written by the frontend build, for the app window.
