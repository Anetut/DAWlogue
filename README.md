# <img src="frontend/public/icon.svg" alt="" width="36" align="absmiddle"> ReDAWnance

**Version control for Ableton Live projects.** Every save in Live is kept by itself. Name the moments that matter as versions, browse your song's history as a tree, listen back, and return to any version. Everything stays on your computer.

![ReDAWnance with a song open: the history tree on the left, with a branch, and the selected version's changes in words on the right](docs/images/history.png)

## What it does

| Feature | What it means for you |
|---|---|
| **Keeps every save** | Save in Live as usual; each save appears in the history a few seconds later. |
| **Reminds you to save** | Unsaved changes in Live for too long? You get a reminder, or ReDAWnance saves for you when you pause (Windows, experimental). |
| **Finds your projects** | Every project you've opened is remembered, and a search of any folder finds the others, with or without a history. |
| **Starts with your song's past** | The first time you open a project, the older sets Live kept in its Backup folder become the start of its history. |
| **Names versions** | Click **Save version** to turn a moment into v1.0, v1.1… with a note. |
| **Says what changed** | Tempo, tracks, devices, notes, mixer, automation, samples: in words, for every save and version. |
| **Goes back safely** | Restore any version: what you had is kept first. Or discard what changed since the version you're on (it goes to the Recycle Bin). A new idea after going back becomes its own branch. |
| **Plays versions back** | Export a mix from Live into the project's Exports folder and it's attached to its version by itself, without becoming part of it. Listen to any version later. |
| **Stays small** | Each file is stored once, so samples that don't change cost no extra space. |
| **Stays private** | No account, no upload. The history lives in a hidden folder in your project. |

## See it in action

A song grows from a drum groove to two piano ideas on their own branches. Each version can be listened to, restored or saved as a copy (2:40, with sound):

https://github.com/user-attachments/assets/88e07f41-9516-4fad-a4ac-6224b5b768f5

## How it works

```mermaid
flowchart LR
    live["Ableton Live"] -- "you save (Ctrl+S)" --> folder[("Project folder<br/>Song.als, Samples/")]
    folder -- "ReDAWnance notices<br/>and keeps the save" --> history[(".redawnance/<br/>every save and version")]
    history -- "Restore: the folder<br/>becomes that version" --> folder
    history -- "Save as copy" --> copy[("Song v1.0/")]
```

ReDAWnance watches your project folder while it runs, even with its window closed to the tray. When Live saves the set, it stores what changed in a hidden `.redawnance` folder inside the project, each file named by its content, like Git. Restoring copies a version's files back.

The guide for musicians: [docs/USER_GUIDE.md](docs/USER_GUIDE.md). The app shows the same guide under **? › How to use ReDAWnance**.

## Run it from source

| You need | Version |
|---|---|
| Windows 10/11 or macOS | Where Ableton Live runs. Linux works too (see below), without Live. |
| Python | 3.13 or newer |
| Node.js | 22.22+ or 24.15+, only to build the window's page |

<details>
<summary><b>Windows</b></summary>

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt -c constraints.txt
cd frontend && npm install && npm run build && cd ..
python -m redawnance
```
</details>

<details>
<summary><b>macOS</b></summary>

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt -c constraints.txt
cd frontend && npm install && npm run build && cd ..
python -m redawnance
```
</details>

<details>
<summary><b>Linux</b> (Ubuntu 25.04+ or Debian 13+)</summary>

The window needs WebKitGTK from the system, so the virtual environment must see the system's Python packages. GStreamer plays the audio previews; `xdg-utils` opens sets and folders.

```
sudo apt install python3-venv python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.1 gstreamer1.0-plugins-good gstreamer1.0-libav xdg-utils
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt -c constraints.txt
cd frontend && npm install && npm run build && cd ..
python -m redawnance
```

Ableton Live has no Linux version, so there is no Linux build. The code runs and is tested there, ready for a DAW that runs on Linux; **Open in Ableton** works only if a program (Live under Wine, say) opens `.als` files.
</details>

## Develop

```
cd frontend && npm run dev          # terminal 1: the page, reloading on every change
python -m redawnance --dev            # terminal 2: the app, with the web inspector
```

| Check | Command |
|---|---|
| Python tests | `pytest` (one folder: `pytest tests/core -v`; by name: `pytest -k label`) |
| Python format and lint | `ruff format . && ruff check .` |
| Python types (strict) | `mypy` |
| Frontend: lint, format, tests, build | `npm run check` (inside `frontend/`) |
| Frontend tests only | `npm test` |

### Where things are

| Folder | What's in it |
|---|---|
| `redawnance/` | The app, in Python: `core/` (rules, no files touched), `storage/` (the history on disk), `daws/` (everything about Ableton Live), `services/` (what the user can do, grouped by feature), `api/` (the calls the page makes), `desktop/` (the window, tray and system), `texts/` (every message) |
| `frontend/` | The window's page, in Angular: `src/app/` has one folder per part of the window, `backend/` for the calls to Python, and `shared/texts/` for the page's wording |
| `tests/` | Python tests, mirroring `redawnance/` |
| `tools/` | Building the app, checking the installer and the version, redrawing icons |
| `packaging/` | PyInstaller and Inno Setup files for the installer |
| `docs/` | The user guide, the architecture, the manual test checklist |

To find the file for a change ("the wording of a message", "what a change summary says", "a tour step"), see [Where to change what](docs/ARCHITECTURE.md#where-to-change-what) in the architecture, and [How to extend](docs/ARCHITECTURE.md#how-to-extend) for a new call, preference, language or DAW.

- Python tests live in `tests/`, mirroring the package: `tests/core/test_version_label.py` tests `redawnance/core/version_label.py`. Builders for test data are in `tests/builders/`. `tests/fixtures/live_12_project/` holds four saves of a small project Ableton Live 12 really wrote, so the tests read, snapshot and restore real sets too. Any warning fails the tests.
- Frontend tests sit next to the code they test (`header-bar.spec.ts` next to `header-bar.ts`).
- GitHub runs every check on each push (`.github/workflows/checks.yml`), the Python ones on Windows, macOS and Linux. It also checks the version: a `feat` commit must raise the minor version in `redawnance/__init__.py`, a `fix` the patch version, anything else must leave it. Locally: `python -m tools.check_version_bump origin/main HEAD`.
- `constraints.txt` holds the exact version of every Python package. The installs above, GitHub and the build all use it, so they run with the same versions the checks passed with. How to update them is at the top of the file.
- The app icon is `frontend/public/icon.svg`. After changing it, run `python -m tools.render_icons` (on Windows) to redraw the icons in `redawnance/desktop/icons/`.
- The user guide's pictures are in `docs/images/`; the frontend build copies them into the app, so the guide in the app shows them too. In the guide, `##` headings are groups and `###` headings topics: the app lists them and shows one topic at a time, with search. Keep that shape when you add to it, and link to another topic with its heading's anchor (`[Settings](#settings)`).

## Build the app people install

Run this on the system you build for (Windows builds Windows, a Mac builds macOS):

```
python -m tools.build_app
```

| It needs | Install with |
|---|---|
| python.org's Python 3.13 (never Anaconda's) | Windows: `winget install Python.Python.3.13 --scope user` |
| Inno Setup 6 (Windows only) | `winget install JRSoftware.InnoSetup --scope user` |

```mermaid
flowchart LR
    env["Clean build environment<br/>build/venv"] --> page["Build the page<br/>npm run build"]
    page --> notices["Regenerate<br/>THIRD_PARTY_NOTICES.md"]
    notices --> pack["PyInstaller<br/>dist/ReDAWnance/"]
    pack --> setup["Inno Setup (Windows)<br/>dist/ReDAWnance-x.y.z-Setup.exe"]
```

On Linux, the build then adds the system libraries PyInstaller took along (GTK, WebKitGTK, PyGObject, mostly LGPL) to the app's `THIRD_PARTY_NOTICES.md`, each with its Debian package's copyright file (`tools/linux_library_notices.py`).

The installer shows the license agreement, installs for the current user without administrator rights, adds a Start-menu entry and an uninstaller (which asks whether to remove the app's settings and logs too, never a project's history), and installs Microsoft Edge WebView2 where it's missing.

Then check the installer on a machine without ReDAWnance: `python -m tools.check_installer` installs it into a temporary folder, starts it once (its settings and logs go there too) and uninstalls it. It refuses to run where ReDAWnance is installed, because uninstalling would remove that installation's entry from Windows' list of apps. GitHub runs the same check on a clean Windows machine after every push to main, and on demand from the Actions tab (`.github/workflows/installer.yml`).

### Signing

Without a code-signing certificate, Windows warns before the first start ("Windows protected your PC" › **More info** › **Run anyway**). With one, set `REDAWNANCE_SIGN_COMMAND` to its signing command, with `$f` for the file (for example `signtool sign /fd SHA256 /a /tr http://timestamp.digicert.com /td SHA256 $f`), and the build signs the app and its installer. Signing happens only on the machine that holds the certificate, never on GitHub.

macOS builds are not signed or notarized yet: that needs an Apple Developer ID. Until then a Mac build is for testing only (macOS blocks it until it is allowed under **System Settings › Privacy & Security**).

## Documentation

| Read | To learn |
|---|---|
| [User guide](docs/USER_GUIDE.md) | How to use ReDAWnance, step by step, with pictures |
| [Architecture](docs/ARCHITECTURE.md) | How the code is built, with diagrams, a glossary and where to change what |
| [What the change summary understands](docs/ABLETON_FEATURES.md) | Which Ableton changes ReDAWnance can put into words |
| [Testing by hand](docs/TESTING.md) | A checklist to try every feature |

## License

All rights reserved. You may not use, copy, modify or distribute this code without written permission. See [LICENSE](LICENSE).

The released app is used under the [End-User License Agreement](EULA.md). What it stores and where (it sends nothing anywhere): the [privacy notice](PRIVACY.md). The app shows both, and the third-party notices, under **? › License and privacy**.

It includes open-source components under their own licenses: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for the Python side (regenerate it with `python -m tools.third_party_notices` on each system before packaging), and `redawnance/web/3rdpartylicenses.txt`, written by the frontend build, for the page.
