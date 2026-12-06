# Ableton VCS

Version control for Ableton Live projects. Save snapshots, browse your project's history as a tree, and roll back to any version. Everything stays local; samples are stored only once.

## Requirements
- Windows 10/11, macOS or Linux. The window uses the system's own web view: Edge WebView2 on Windows, WebKit on macOS, WebKitGTK on Linux.
- Python 3.12+
- Node.js 22.22+ or 24.15+ (only for building the Angular frontend)

Ableton Live itself runs on Windows and macOS only. On Linux the app tracks, restores and copies projects, but **Open in Ableton** only works if a program (for example Live under Wine) is set up to open `.als` files.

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

Linux (Ubuntu/Debian; other distributions have the same packages under similar names). The window needs WebKitGTK from the system, so the virtual environment must see the system's Python packages:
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
python -m ableton_vcs
```

## Using it
The app works with what Ableton has saved to disk. Changes you have not saved in Ableton (Ctrl+S, ⌘S on a Mac) are not detected, so save your set before taking a snapshot or restoring.

1. **Open project…** and pick the Ableton project folder (the one containing your `.als`). The app reopens it next time. To switch between projects, click the project name at the top left: it lists the last 10 projects you opened, plus **Open project folder…** for a new one. The **×** next to a project takes it off the list; the project folder and its history stay untouched.
2. The tree shows every version with what changed: tempo, tracks, devices, notes, mixer, automation, samples, files. Point at a card or a dot to highlight both; clicking a dot selects its version. "You are here" marks the version the project folder matches; the header shows when you have changed anything since then (it checks when you switch back to the app, for example after saving in Ableton, and every 15 seconds), and **View changes** lists what.
3. Save your set in Ableton, then **Save snapshot** (or Ctrl+S / ⌘S). The dialog first lists what changed since your current version, so you can decide whether it is worth a new one. If you undid your way back to an earlier version, it says so ("Sounds like v1.0 again"). The name is filled in with the next version (v1.2 after v1.1); change it if you like and add a note.
4. To go back, save your set in Live, select a version and click **Restore this version…**. The project folder becomes exactly that version; changes in the folder that are not in a snapshot yet are saved as an automatic snapshot first. Restoring the version you are on throws away what changed since (it is kept as an automatic snapshot too). Then click **Open in Ableton**. If Live asks whether to save the current set, choose **Don't Save**, or the old set is written over the restored one.
5. Your next snapshot after a restore starts a new branch, drawn to the right of the line it comes from. Its name adds a level: the first branch from v1.5 is v1.5.1 (then v1.5.2, v1.5.3 on that branch), later branches from v1.5 are v1.5a, v1.5b. A name without a number continues with .1: test → test.1 → test.2.
6. On the version you are on ("You are here"), **Open in Ableton** opens the set in your project folder itself, not a copy. To look at an old version without touching your project, click **Open as copy…** and pick where to put it. The version is written into a new folder (`<project> v1.0`), which you can open in Ableton straight away.
7. If your set uses samples from outside the project folder (a sample library, Downloads, another project), the header shows **⚠ N samples outside the project**. Snapshots cannot save those files; click the warning to see them, then use **File › Collect All and Save** in Live to copy them into the project. The next snapshot then says `1 sample collected into the project`.
8. To hear a version later, export its mix from Ableton (File › Export Audio/Video), select the version and click **Attach audio file…** under **Audio preview** in the details panel. The app keeps its own copy of the file, so you can move or delete the export afterwards. Versions with a preview get a **▶** button on their card in the tree: one click plays the mix, **■** stops it. Only one preview plays at a time. The **⋮** button next to the player has **Replace audio file…**, **Download preview…**, which saves the audio file wherever you want it (for example to send the mix to someone), and **Remove preview…**, which unlinks the audio from the version after asking.
9. Click **Add a note** or **Edit note** under a version to write its note (Ctrl+Enter or ⌘Return saves), and **Rename** next to its branch to give a line of versions a name such as "half time". An empty name brings back the automatic one.
10. To free disk space, choose **⋮ › Clean up history…** in the header. It shows how much the history takes and how much is no longer needed by any version (replaced or removed previews, leftovers of an interrupted save), and removes only that. No version changes.
11. To delete a version you don't need, select it and click **Delete this version…** at the bottom of the details panel. If versions were saved from it, you choose: keep them (they follow on from the version before it, with what changed worked out again) or delete them too, with every branch that grew out of it. The dialog shows how much space each choice frees. The version your project is on can't be deleted, and your project folder is never touched.

## If something goes wrong

The app writes what it does to a log file, `ableton-vcs.log`, in `%APPDATA%\AbletonVCS\logs` on Windows, `~/Library/Application Support/AbletonVCS/logs` on macOS and `~/.config/AbletonVCS/logs` on Linux (the last five older ones are kept next to it, up to 1 MB each). Choose **⋮ › Open log folder** in the header to find it. Each line says what was done and how long it took; failures say why, and unexpected errors include the full technical details. The log contains file and folder names from your projects, but nothing is ever sent anywhere.

## Development (live-reloading frontend)
```
cd frontend && npm run dev          # terminal 1
python -m ableton_vcs --dev         # terminal 2 (also enables the web inspector)
```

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

Tests live in `tests/`, which mirrors the package: `tests/core/test_version_label.py` tests `ableton_vcs/core/version_label.py`. They use pytest with plain `assert` statements; helpers that build test data are in `tests/builders/`. Any warning raised during the tests counts as a failure. Frontend tests follow the Angular convention and sit next to the code they test (`header-bar.spec.ts` next to `header-bar.ts`).

GitHub runs all of these checks on every push (`.github/workflows/checks.yml`), the Python ones on Windows, macOS and Linux, together with a version check: a `feat` commit must raise the minor version in `ableton_vcs/__init__.py`, a `fix` the patch version, and other commit types must leave it unchanged. Run it locally with `python -m tools.check_version_bump origin/main HEAD`.

## How it works
Snapshots are kept in a hidden `.ableton-vcs/` folder inside your project. Every file is stored once by its content hash, so unchanged samples cost no extra disk space between versions.

- How the code is organised, with diagrams: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- Which Ableton changes the summary can describe: [docs/ABLETON_FEATURES.md](docs/ABLETON_FEATURES.md)
- How to test the app by hand, flow by flow: [docs/TESTING.md](docs/TESTING.md)

## License
All rights reserved. You may not use, copy, modify or distribute this code without written permission. See [LICENSE](LICENSE).
