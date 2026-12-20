# Testing by hand

A checklist for testing the app. How each feature is meant to work is in the [user guide](USER_GUIDE.md). If something looks wrong, note the steps and attach the log (**? › Open log folder**).

## What you need
- Windows 10/11, macOS or Linux.
- Ableton Live 10 or newer (Windows and macOS only; for Linux see [Testing on Linux in a VM](#testing-on-linux-in-a-vm)).
- Python 3.13+.
- Node.js 22.22+ or 24.15+ (only to build the frontend).

## Setup
From the repository folder, once (on macOS use `python3` and `source .venv/bin/activate`):
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cd frontend && npm install && npm run build
```
Start the app (with `.venv` active): `python -m dawlogue`

Shortcuts are written for Windows and Linux; on a Mac use ⌘ instead of Ctrl (⌘S, ⌘Return).

## Test project
- Use a **copy** of an Ableton project, never your only copy. A small one (a few tracks, a few samples) is enough for most flows; one large project (1 GB+) is useful for checking speed.

## Who uses it and why
A musician working on a song wants to try ideas without losing earlier ones: save a version, experiment, go back, branch off, and compare versions by ear.

## Requirements
What the app must do. Each flow below says which ones it checks.

| # | Requirement |
|---|---|
| R1 | Opens any Ableton project folder and remembers the last 10 projects. |
| R2 | A snapshot saves the whole project folder as it is on disk; unchanged files take no extra space. |
| R3 | Each version lists what changed in words (tempo, tracks, devices, notes, mixer, automation, samples, files). |
| R4 | Changes Live saves on every click (selection, zoom, solo, playhead) are not reported as changes. |
| R5 | The header shows when the project changed since the current version, within 15 seconds or when you switch back to the app. |
| R6 | Names are suggested: v1.0, v1.1 on a line; v1.0.1, then v1.0a for branches. |
| R7 | Restore makes the project folder exactly that version. |
| R8 | No work is lost: changes not in a snapshot are saved as an automatic snapshot before a restore. |
| R9 | Open as copy writes a version into a new folder and never touches the project. |
| R10 | Samples outside the project folder are pointed out, since snapshots can't save them. |
| R11 | A version can have an audio preview; the app keeps its own copy, and one plays at a time. |
| R12 | Notes and branch names can be changed and are kept after a restart. |
| R13 | Deleting a version never deletes the current one and never touches the project folder. |
| R14 | Clean up removes only stored data no version needs. |
| R15 | Everything stays on the computer, in the project's hidden `.dawlogue/` folder; problems are written to the log. |
| R16 | Works the same on Windows, macOS and Linux; on a Mac the shortcuts and their text use ⌘. |

## Flows

### 1. Open a project (R1)
1. Start the app and click **Open project…**, pick the project folder.
2. Close and restart the app.
3. Open a second project from the project name at the top left › **Open project folder…**, then switch back via the list.
4. Click **×** next to a project in the list.
5. Open a project, choose **Project › Close project**, then restart the app.
6. Collapse the details panel with the arrow in its corner, restart, then open it again.
7. Choose **? › How to use DAWlogue**, scroll to the end, close it with **Close** and with Escape. Do the same with **? › License and privacy**.

Expect: the tree shows "No snapshots yet"; after restart the same project opens; the list shows both projects; **×** only removes it from the list (the folder and its `.dawlogue/` stay). Closing goes back to the start screen with the project still in the recent list, and the app starts there next time. The panel stays collapsed after the restart, showing the selected version's name. The guide shows the same text as docs/USER_GUIDE.md, with its steps numbered and button names in bold; **License and privacy** shows EULA.md, PRIVACY.md and THIRD_PARTY_NOTICES.md one after the other, license texts in grey boxes.

### 2. Save snapshots (R2, R3, R5, R6)
1. Click **Save snapshot**. Name is `v1.0`; save it.
2. In Live, change the tempo, add a track and a device, draw a few notes. Save in Live (Ctrl+S).
3. Switch back to the app.
4. Press Ctrl+S in the app, add a note, save.

Expect: the header changes to "Modified on disk since v1.0" within a few seconds; **View changes** and the snapshot dialog list the changes in words (tempo, track, device, notes); the name suggested is `v1.1`; the new card shows the same lines.

### 3. Changes the app should ignore (R4)
1. In Live, only click around (select, scroll, solo, move the playhead) and save.
2. In Live, undo a change back to the previous version and save.

Expect: (1) the header says "saved again, nothing tracked changed". (2) the snapshot dialog says "Sounds like v1.x again" or "Back to v1.x".

### 4. Restore and branch (R6, R7, R8)
1. Save in Live, select `v1.0`, click **Restore this version…**, confirm.
2. Click **Open in Ableton**; in Live choose **Don't Save** if asked.
3. Change something, save in Live, save a snapshot.
4. Restore `v1.0` again and save another snapshot from it.

Expect: Live opens the old set; if there were unsnapshotted changes, an **automatic** snapshot appears first; the new snapshots are `v1.0.1` and then `v1.0a`, each on a new lane to the right; "You are here" moves with each restore.

### 5. Throw away changes (R7, R8)
1. Change something in Live and save. Select the "You are here" version, click **Restore this version…**.

Expect: the folder is back to that version; what you had is kept as an automatic snapshot.

### 6. Open an old version as a copy (R9)
1. Select an older version, click **Open as copy…**, pick a folder, open it in Ableton.

Expect: a new folder `<project> v1.0` opens in Live; your project folder and the header status are unchanged.

### 7. Samples outside the project (R10)
1. Drag a sample into the set from outside the project folder (e.g. Downloads). Save in Live.
2. Click the **⚠ 1 sample outside the project** warning in the header.
3. In Live, **File › Collect All and Save**, then save a snapshot.

Expect: the warning lists the file; after collecting it disappears and the snapshot says "1 sample collected into the project".

### 8. Audio previews (R11)
1. Export a mix from Live. Select a version › **Attach audio file…**, pick the export, then delete the export file.
2. Click **▶** on the card, then **▶** on another card.
3. Click **▶** on the selected version's card, pause it with **❚❚** in the details panel, drag the slider, then click **▶** on the card again.
4. Use **⋮ › Replace audio file…**, **Download preview…**, **Remove preview…**.

Expect: the preview still plays after the export is deleted; only one plays at a time; both buttons show **❚❚** while playing; the panel's player moves while the tree's ▶ plays; playing again resumes where it was paused; download saves a working file; remove asks first.

### 9. Notes and branch names (R12)
1. **Add a note** / **Edit note** on a version; save with Ctrl+Enter, cancel with Escape.
2. **Rename** a branch to "half time", then rename it to an empty name.

Expect: changes show at once and survive a restart; the empty name brings back the automatic one.

### 10. Delete a version and clean up (R13, R14)
1. Delete a version with no later versions.
2. Delete a version that has later versions: once with **Keep …**, once with **Delete them too**.
3. Try to delete the "You are here" version.
4. **Project › Clean up history…**

Expect: the dialog shows the space each choice frees; kept versions reattach to the version before and their change lines are recalculated; the current version can't be deleted, and **Delete them too** is greyed out when it is among the later versions; cleanup removes only unused data and no version changes; the project folder is never touched.

## Edge cases worth trying
- Live still open with unsaved changes when you restore: the dialog warns and lists the steps.
- Restore or snapshot while Live is saving, or quit the app mid-snapshot: no version should be lost or damaged.
- A project with several `.als` files, or from Live 10.
- Rename or move the project folder, then open it again.
- Start DAWlogue twice and open the same project in both: the second window refuses with a message. Close the first window and the second can open it.
- A very large project: saving the first snapshot can be slow; later ones should be fast.

## Testing on Linux in a VM
Ableton Live does not run on Linux, so on Linux you test everything except Live itself.

**Prerequisites**
- A VM app: VirtualBox or VMware (Windows), UTM or Parallels (Mac).
- Ubuntu 25.04 Desktop or newer (or Debian 13), which comes with Python 3.13, with at least 2 CPUs, 4 GB RAM and 30 GB disk.
- Internet in the VM, and a way to get files in: a shared folder, a USB stick or a download.
- One or two Ableton projects made on Windows or a Mac, **with their `Backup` folder** (Live keeps your last saves there).

**Install** (in a terminal in the VM)
```
sudo apt update
sudo apt install git python3-venv python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.1 gstreamer1.0-plugins-good gstreamer1.0-libav xdg-utils
```
Install Node.js 24 from nodejs.org (Ubuntu's own `nodejs` package is too old). Then get the code into the VM and, in its folder:
```
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cd frontend && npm install && npm run build && cd ..
pytest
python -m dawlogue
```
`pytest` should pass, with 3 Windows-only tests skipped.

**Instead of saving in Live**, copy an older set from the project's `Backup` folder over the main set (for example `Backup/Song [2026-12-01 101010].als` → `Song.als`). To the app that looks exactly like a save in Live. Adding or deleting a file in `Samples/` works too.

**Check on Linux in particular**
- Flows 1, 2, 4, 5, 6, 8, 9 and 10 work as on Windows, with the backup trick in place of Live.
- **Open in Ableton** (unless Live runs under Wine) either says no program is set up to open Ableton sets, or opens the set in the program for compressed files, since an `.als` is a gzip file. Either way nothing else breaks.
- **? › Open log folder** opens `~/.config/DAWlogue/logs` in the file manager.
- `.dawlogue/` is hidden in the file manager (Ctrl+H shows it).
- Audio previews play (WAV, MP3, FLAC).
- A project made on Windows lists its samples outside the project as missing (their `C:/...` paths don't exist on Linux).

## What to report
The system (Windows, macOS or Linux), the steps, what you expected, what happened, a screenshot, and the log file.
