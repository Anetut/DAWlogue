# Testing by hand

A checklist to try every feature in the real app. How each one is meant to work is in the [user guide](USER_GUIDE.md). If something looks wrong, note the steps and attach the log (**? › Open log folder**).

## What you need

| | |
|---|---|
| System | Windows 10/11, macOS or Linux |
| Ableton Live | 10 or newer (Windows and macOS; for Linux see [Testing on Linux](#testing-on-linux-in-a-vm)) |
| Python | 3.13 or newer |
| Node.js | 22.22+ or 24.15+, only to build the page |
| A test project | A **copy** of an Ableton project, never your only one. A small one is enough for most flows; a large one (1 GB+) shows the speed. |

Setup, once, from the repository folder (on macOS use `python3` and `source .venv/bin/activate`):

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cd frontend && npm install && npm run build
```

Start the app with `python -m redawnance`. Shortcuts are written for Windows and Linux; on a Mac use ⌘ instead of Ctrl.

## Requirements

What the app must do. Each flow below says which ones it checks.

| # | Requirement |
|---|---|
| R1 | Opens any Ableton project folder, starts its history with a Starting point, and remembers the last 10 projects. |
| R2 | A version keeps the whole project folder as it is on disk; unchanged files take no extra space. |
| R3 | Each save and version lists what changed in words (tempo, tracks, devices, notes, mixer, automation, samples, files). |
| R4 | Changes Live saves on every click (selection, zoom, solo, playhead) are not reported as changes. |
| R5 | The header shows when the project changed since the current version, within 15 seconds or when you switch back to the app. |
| R6 | Names are suggested: v1.0, v1.1 on a line; v1.0.1, then v1.0a for branches. |
| R7 | Restore makes the project folder exactly that version. |
| R8 | No work is lost: what isn't in the history yet is kept before a restore. |
| R9 | Save as copy writes a version into a new folder, under the name chosen, and never touches the project. |
| R10 | Samples outside the project folder are pointed out, since versions can't keep them. |
| R11 | A version can have an audio preview; the app keeps its own copy, and one plays at a time. |
| R12 | Notes and branch names can be changed and are kept after a restart. |
| R13 | Deleting never deletes the version the project is on and never touches the project folder. |
| R14 | Clean up removes only stored data no version needs. |
| R15 | Every save in Live is kept while the app runs, also with its window closed to the tray. |
| R16 | Preferences are in Settings, reachable with or without a project, and kept per user. |
| R17 | Everything stays on the computer; problems are written to the log. |
| R18 | Works the same on Windows, macOS and Linux; on a Mac the shortcuts and their text use ⌘. |
| R19 | Unsaved changes in Live are reminded of after the chosen time; a save for the user goes only to Live in front, after a pause, for a saved set of the open project. |

## Flows

### 1. Open a project (R1)

1. Start with no recent projects (a new user, or every project taken off the list): the welcome screen shows a picture and three steps, centred. Click **Open project…** and pick a project folder whose `Backup` folder holds older sets (any project you saved in Live a few times).
2. Close and restart the app.
3. Open a second project from the project name at the top left › **Open project folder…**, then switch back through the list. Click **×** next to one.
4. **Project › Close project**, then restart the app.
5. Fold the details panel with the round arrow beside the version's name (also with a long list of changes, so the panel scrolls), restart, open it again from the arrow at the top of the strip.
6. **? › How to use ReDAWnance** opens on **In short**. Pick topics in the list, follow a link in the text (like **Settings**) and **Next** › to the end. Search "recycle bin": the matching topics show with a line of their text; open one. Narrow the window: the list becomes a picker. Close with the **×** and with Esc; it opens again on the topic read last. Then **? › License and privacy**: scroll to the end and close it.

Expect: while opening, the window says how many older saves it reads from Live's Backup folder; they appear under the **Starting point** as a run of saves tagged **Live backup**, oldest at the bottom, with Live's dates, and each one's details say only its set comes from then; restoring one brings its set back; after the restart the same project opens; **×** only takes it off the list. After closing, the app starts on the welcome screen, the picture and steps on the left and the recent projects with **Open project folder…** on the right (recent projects first in a narrow window). The panel stays folded after the restart. The guide shows the same text and pictures as docs/USER_GUIDE.md, with its tables; diagrams are left out.

### 2. Saves are kept by themselves (R3, R5, R15)

1. In Live, change the tempo and save (Ctrl+S). Wait a few seconds.
2. Save twice more with small changes.
3. Click the folded **3 saves since …** row, select a save, then fold it again from its heading.
4. On a save, click **Name it as a version…** and save the suggested name.

Expect: each save appears in the tree within seconds, with what changed; the run folds into one row; the named save becomes a version (v1.0.1 after v1.0) without copying anything again.

### 3. Save a version (R2, R3, R6)

1. In Live, add a track and a device, draw a few notes, and save.
2. Switch back to the app; press Ctrl+S in the app, add a note, save.

Expect: the header says "Changed on disk since …" within a few seconds; **View changes** (the button beside it, "Changes" in a narrower window) and the dialog list the changes in words; the suggested name follows the last one; the new row shows the same lines.

### 4. Changes the app should ignore (R4)

1. In Live, only click around (select, scroll, solo, move the playhead) and save.
2. In Live, undo back to the previous version and save.

Expect: (1) the header says "saved again, nothing changed". (2) the Save version dialog says "Matches v1.x again".

### 5. Restore and branch (R6, R7, R8)

1. Save in Live, select an older version, **Restore this version…**, confirm.
2. **Open in Ableton**; in Live choose **Don't Save** if asked.
3. Change something, save in Live, save a version. Restore the same older version again and save another.
4. **Rename** the branch, then **Make main** on it.

Expect: Live opens the old set; what wasn't in the history yet is kept as a save first; the new versions are v1.0.1 and then v1.0a, each on a lane to the right; **Make main** swaps the lines without changing any version.

### 5a. Discard changes

1. Save a version. In Live, change the tempo and save; delete a sample from the project folder; put an audio file into a new `Loops/` folder; export a mix into `Exports/`.
2. **View changes** › **Discard changes…**: the export is not in the list. Tick nothing, confirm.
3. Repeat step 1, then discard again with the loop ticked.
4. With Live open on the set: discard, then **Reopen in Ableton**.
5. Record a clip in Live (Live holds the new file), tick it, discard.

Expect: 2. the set and the sample are back, the loop and the export stay, nothing new in the tree, the old set is in the Recycle Bin; 3. the loop is in the Recycle Bin too, the export still stays; 4. Live asks to save: **Don't Save** opens the set as the version; 5. "Nothing was changed", naming the recording.

### 6. Open an old version as a copy (R9)

1. Select an older version, **Save as copy…**, change the name (try a taken one and one with `:`), **Save copy**, open it in Live; then save another copy and **Open in ReDAWnance**.

Expect: a new folder `<project> v1.0` opens in Live; the project folder and the header are unchanged.

### 7. Samples outside the project (R10)

1. Drag a sample into the set from outside the project folder (Downloads, say). Save in Live.
2. Click the **⚠ 1 sample outside the project** warning.
3. In Live, **File › Collect All and Save**, then save a version.

Expect: the warning lists the file; after collecting it goes away and the version says "1 sample collected into the project".

4. Link a folder from outside into the project: in a Command Prompt, `mklink /J "<project>\Samples\Library" "<a folder with audio>"` (on macOS `ln -s`). Save a version, then go back to an older one.

Expect: the version doesn't list the files in `Samples\Library`; after going back the link is still there and the linked folder holds what it held before.

5. Take away your access to a folder in the project: in a Command Prompt, `icacls "<project>\Samples\Locked" /deny %USERNAME%:(OI)(CI)(RX)`. Switch to another window and back twice. Click the note, then **Save snapshot**. Give access back with `icacls "<project>\Samples\Locked" /remove:d %USERNAME%` and switch windows again.

Expect: the header shows **⚠ Can't check for changes** instead of the status (in a narrow window **Can't check**); the panel names `Samples/Locked` and "Access is denied"; saving says the same and keeps nothing; with access back the note goes away and the status returns.

### 8. Audio previews (R11)

1. Export a mix from Live. Select a version › **Attach audio file…**, then delete the export.
2. Play it from the tree, then play another version's preview.
3. Pause in the details panel, drag the slider, play again from the tree.
4. **⋮ › Replace audio file…**, **Download preview…**, **Remove preview…**.

Expect: the preview still plays after the export is deleted; only one plays at a time; playing again resumes; remove asks first.

### 8a. Exports attached by themselves

1. Save in Live, then **File › Export Audio/Video** into the project folder (`Exports/Song.wav`).
2. Press **Undo** on the message. Export again over the same file.
3. Change something in Live without saving (a `*` in the title bar), export again.
4. Save, export once more: the version has audio now.
5. Export with **Export individual tracks** on (stems).
6. Record a clip in Live (it lands in `Samples/Recorded`).
7. On a question, click **Settings** and turn off **Attach mixes you export to their version**. Export again, then turn it back on.
8. Export into `Exports/`, then into the project folder itself.
9. **Project › Export folder…**: choose `Mixes/Final` inside the project; then a folder outside the project, export there; tick **Use the same for my other projects** and choose a folder; open Settings and click **Change…** by **Export folder**; open another project; **Use the default**; choose `Samples`; cancel the picker.

Expect: 1. within a few seconds "Song.wav attached to …" and the version plays it; 2. the preview goes away, the new export attaches again; 3. a question that says the changes are not saved, which stays until answered, and **Attach** attaches; 4. a question to replace it, **Keep old mix** leaves the old one; 5. only the full mix is attached or asked about; 6. nothing is asked; 7. Settings opens and the question stays (to answer after closing Settings); while off nothing happens, and turning it back on doesn't bring up the export made meanwhile; 8. into `Exports/`: the header stays "nothing changed"; into the project folder: attached, the header says modified, and the message adds the tip once; 9. with `Mixes/Final`, `Exports/` counts as changed and `Mixes/Final` doesn't; the outside folder's mix is attached; the ticked choice is the other project's folder too; Settings shows the folder and **Change…** swaps Settings for the panel; `Samples` is refused with a reason; cancelling keeps the choice as it was.

### 9. Notes and branch names (R12)

1. **Add a note** / **Edit note**; save with Ctrl+Enter, cancel with Esc.
2. **Rename** a branch to "half time", then to an empty name.

Expect: changes show at once and survive a restart; the empty name brings back the automatic one.

### 10. Delete and free up space (R13, R14)

1. Delete a version with nothing after it; then one with versions after it, once keeping them and once deleting them too.
2. Try to delete the "You are here" version.
3. **Select** above the tree: tick two saves and a version, **Delete**. Then **Select** again and leave with Esc.
4. **Project › Delete saves…**: untick one, delete the rest.
5. **Project › Tidy up saves…**: read the numbers, then **Review them first**.
6. **Project › Clean up history…** and **Project › Unused audio…**.
7. On a test copy: **Project › Delete project history…**. Type a wrong word, then *Delete* with a capital.

Expect: each dialog shows the space it frees; kept versions reattach and their change lines are worked out again; the current version can't be deleted; tidy up never offers versions, saves with a note or preview, or the save you are on; the project folder is never touched. Deleting the history asks for the word *delete*, in any case; the history goes to the Recycle Bin and the project closes.

### 11. Settings (R16)

1. On the welcome screen, click the faders button next to **?**: Settings opens.
2. Open a project and open Settings again. Turn off **Keep every save**, save in Live.
3. Turn it on again, then turn off **Follow the project open in Ableton** and open another song in Live.
4. Turn on **Start when you log in**, check the system's startup list (Windows: Task Manager › Startup apps), then turn it off there and reopen Settings.
5. Turn off **Keep running when the window is closed** with **Start when you log in** on, then close the window.
6. Restart the app.
7. Close Settings with the **×**, with Esc, and with a click outside it. Then open **Save version**, type a note and click outside it; close it with the **×**.

Expect: Settings shows the same switches with or without a project (without one, it says "your music program"); with saves off, a save in Live adds nothing; with following off, ReDAWnance stays put; the login switch matches the system's list both ways; with keeping running off, a note says closing still quits, and closing the window ends ReDAWnance (the tray icon goes too); everything is as you left it after the restart. The Project menu holds no preferences.

### 12. Running in the background (R15)

1. Close the window.
2. Save in Live; then click the tray icon.
3. Close the window again and start ReDAWnance a second time (Start menu, or `python -m redawnance`).
4. Right-click the tray icon › **Quit ReDAWnance**.
5. With **Start when you log in** on, sign out and in again.

Expect: the first close shows a notice once ("ReDAWnance is still running"); the save appears when the window comes back; the second start brings back the same window instead of a new one; Quit ends it; after signing in ReDAWnance runs in the tray without showing its window. On Linux, closing quits.

### 13a. Find projects (R1)

1. On the start screen, click **Find projects on this computer…**; then the same from the project list at the top left.
2. Click a suggested folder under **Look in**, then **Choose a folder…** and pick a drive with many folders; click **Stop** while it runs.
3. Open a project with a history from the results, then **Start history** on one without.
4. On test copies, with one of them open here and another open in a second ReDAWnance window: **Delete histories…**, tick all three, then **Cancel** in the confirmation and in the list. Then tick them again and delete.
5. Search a folder, tick a found project with a history, and delete it.

Expect: before a search, every project opened before is listed, missing ones marked **Not found**; suggestions sharing a name show their parent ("Music (Public)"); the search shows the folder it is in and a growing count, and the window stays responsive meanwhile; results list projects with a history first; closing the dialog stops a running search; **Start history** asks before copying, as opening a new project does. While ticking, only projects with a history have a tick box and the **Open** buttons are gone; cancelling keeps everything as it was. The confirmation lists each project's versions and size, the total, the one open here ("it closes first"), and the one open in the other window as staying, with why; it asks for the word *delete*. After: Find projects says under the list how many went; the histories are in the Recycle Bin, the project folders unchanged, the open project closed, the deleted ones gone from **Opened here before** and the recent list, and a found one shows **No history yet**.

### 13. Follow the project open in Live

1. Open a project in ReDAWnance. In Live, open another song that ReDAWnance already keeps.
2. In Live, open a song ReDAWnance doesn't keep yet.
3. Open a dialog in ReDAWnance, then open another song in Live.

Expect: (1) ReDAWnance switches by itself; (2) and (3) a bar under the header offers **Switch to it** or **Start its history**, and **×** stays.

### 13b. The tour

1. On a fresh start (no settings), the start screen shows **New here?**: click **Take the tour** and go through every step, with → and with **Next**; go back once with ←.
2. Start it again from **? › Take the tour** and press Esc at step 3. Restart ReDAWnance: the offer is gone.
3. Open a project, start the tour, press Esc on a step with a menu open. Start it once more and close the window during the tour, then start ReDAWnance again.
4. During a tour, resize the window narrow and wide, and open another song in Live (with **Follow the project open in Ableton** on).

Expect: each step lights one part (the history, a version's details, note, preview, Restore and Save as copy, Save version, the status, Open in Ableton, the project list, the Project menu, Settings, the Help menu), the menus and Settings open by themselves and close again (Settings lit together with the faders button that opens it), the parts beside a lit one (like Save version) stay dim, and the bubble never covers what it talks about or leaves the window. Nothing under the tour can be clicked, and Tab and Shift+Tab only go round the bubble's buttons (Skip tour, Back, Next), on the Settings step too; a screen reader reads each step's title and text. After the tour: the project open before comes back (or the start screen), no menu stays open, no "Night Drive" in the recent list, and the `ReDAWnance tour` folder in the system's temporary folder is gone. Closed during the tour, the next start opens your own project, not the sample song. Live opening another song during the tour doesn't switch away from it; the spotlight follows the window's size.

### 14. Unsaved changes in Live (R19, Windows)

1. In Settings, with **Remind me** on, set **After** to 5 min: drag the fader (the field follows), then type 75 and press Enter, then type 5. Reopen Settings. In Live, change something and don't save; work in another program.
2. Save in Live. Change something again, then turn on **Save for me when I pause** and stay in Live, without touching keyboard or mouse after 5 minutes.
3. Change something again; after 5 minutes keep playing with the mouse in Live for a minute.
4. Change something in a new, never-saved set (**File › New Live Set**), and in a set of a project ReDAWnance doesn't have open.
5. With **Save for me when I pause**, start recording in Live past the 5 minutes.
6. Turn **Remind me** off, keep **Save for me when I pause** on, change something and switch to another program for 10 minutes; then come back to Live and pause.
7. Turn both off.

Expect: (1) a notification from the tray after 5 minutes, naming the set and saying ReDAWnance keeps every save; again 5 minutes later while still unsaved. (2) Saving stops the reminders; with **Save for me**, the `*` in Live's title goes away by itself a few seconds after you pause, and the save appears in the history. (3) no save while you work; after a minute without a pause, a reminder. (4) only reminders, never a save. (5) Live says it can't save while recording; the recording goes on. (6) no notification at all; the save happens a few seconds after you pause in Live. (7) nothing at all, and **After** is hidden. Typing 75 shows 60; the value stays after reopening.

## Edge cases worth trying

- Live open with unsaved changes when you restore: the dialog warns and lists the steps.
- Restore or save a version while Live is saving, or quit mid-snapshot: no version is lost or damaged.
- A new recording still open in Live: the header says "1 file in use"; clicking it lists the file with **Show in Explorer**, which opens Explorer with it selected; a version saves it as pending and adds it once Live lets go, and the open list then says every file can be read.
- A project with several `.als` files, or from Live 10.
- Rename or move the project folder, then open it again.
- A very large project: the first open copies everything and can be slow; later versions are fast.
- A big set (Live's demo "Patience"): right after saving in Live, click around the tree and open a version's details; nothing waits for the set to be read.

## Testing on Linux in a VM

Ableton Live doesn't run on Linux, so on Linux you test everything except Live itself.

| You need | |
|---|---|
| A VM app | VirtualBox or VMware (Windows), UTM or Parallels (Mac) |
| The system | Ubuntu 25.04 Desktop or newer (or Debian 13), with 2 CPUs, 4 GB RAM and 30 GB disk |
| Files in | A shared folder, a USB stick or a download |
| Projects | One or two Ableton projects made on Windows or a Mac, **with their `Backup` folder** |

Install, in a terminal in the VM:

```
sudo apt update
sudo apt install git python3-venv python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-webkit2-4.1 gstreamer1.0-plugins-good gstreamer1.0-libav xdg-utils
```

Install Node.js 24 from nodejs.org (Ubuntu's own `nodejs` is too old). Then, in the code's folder:

```
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cd frontend && npm install && npm run build && cd ..
pytest
python -m redawnance
```

`pytest` should pass, with the Windows-only tests skipped.

**Instead of saving in Live**, copy an older set from the project's `Backup` folder over the main set (`Backup/Song [2026-12-01 101010].als` → `Song.als`). To ReDAWnance that looks exactly like a save in Live.

Check on Linux in particular:

- Flows 1 to 6 and 8 to 11 work as on Windows, with the backup trick in place of Live.
- Closing the window quits (there is no tray on Linux yet); **Start when you log in** writes `~/.config/autostart/redawnance.desktop`.
- **Open in Ableton** either says no program opens Ableton sets, or opens the set in the program for compressed files. Nothing else breaks.
- **? › Open log folder** opens `~/.config/ReDAWnance/logs`; `.redawnance/` is hidden in the file manager (Ctrl+H shows it).
- Audio previews play (WAV, MP3, FLAC).
- A project made on Windows lists its outside samples as missing (their `C:/...` paths don't exist on Linux).

## What to report

The system, the steps, what you expected, what happened, a screenshot, and the log file.
