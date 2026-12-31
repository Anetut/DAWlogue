# ReDAWnance user guide

ReDAWnance keeps every version of your Ableton songs, so you can try ideas without being afraid of losing what you had. Everything stays on your computer: nothing is uploaded, and you don't need an account.

![ReDAWnance with a song open: the history on the left, the selected version's details on the right](images/history.png)

## In short

| You do this | ReDAWnance does this |
|---|---|
| Open your project folder, once | Starts the song's history with the project as it is: the **Starting point** |
| Save your set in Live (Ctrl+S) | Keeps that save by itself, a few seconds later |
| Click **Save version** | Turns this moment into a named version: v1.0, v1.1… |
| Click **Restore this version…** | Puts your project folder back exactly as that version was |
| Change something after going back | Starts a new branch, so the line you came from stays as it was |

One rule to remember: ReDAWnance sees only what Live has saved to disk. Save your set in Live (Ctrl+S, ⌘S on a Mac) before you save a version or go back to one.

## What you see in the history

The history is a tree, newest at the top. The line on the left connects each version to the one it came from; a branch gets its own line, in its own colour.

| In the tree | What it is | How it gets there |
|---|---|---|
| **Starting point** (diamond) | Your project exactly as it was when ReDAWnance first opened it | By itself, once |
| **Save** (small dot, a time like 8:20 PM) | One save in Live | By itself, each time you save in Live |
| **Saves in a row** (a stack of saves, "3 saves since v1.0") | Several saves one after another, folded into one row so the versions stand out; click to open | By itself |
| **Version** (big dot, a name like v1.0) | A moment you named, with a note if you like | **Save version**, or **Name it as a version…** on a save |
| **Automatic version** (tagged ⚡ automatic) | Work not kept yet, saved just before you went back to an older version | By itself, only when **Keep every save** is off |

**You are here** marks the version or save your project folder matches right now. The header next to the project name says whether anything changed since: **On v1.1 · nothing changed on disk**, or **Modified on disk since v1.1** with a button to see what. ReDAWnance checks when you come back to its window and every 15 seconds.

Click any row to see its details on the right: everything that changed, in words. The song first (tempo, time signature, locators), then tracks added or removed, then each changed track under its name, then samples and files. The first version has nothing before it, so it describes the whole project instead. The small round arrow beside the version's name folds the panel away to give the tree more room; the arrow at the top of the thin strip brings it back.

Which changes ReDAWnance can put into words is listed in [What the change summary understands](ABLETON_FEATURES.md). Every version still keeps your whole project, whether a change is described or not.

## 1. Open a project

The first time you start ReDAWnance, it shows how it works in three steps:

![The first start: a song's history drawn as a timeline, and three steps: open your project folder, save in Live as usual, name a moment and go back any time](images/first-start.png)

1. Click **Open project…** and pick the folder that holds your `.als` set.
2. The first time, ReDAWnance copies the whole project into its history once (it shows how much while it does). That copy is the **Starting point**, so you can always get back to the song as it was.
3. Next time you start ReDAWnance, it opens the same project again.

![The start screen once you have projects: the same picture and steps, with your recent projects and the button to open a folder beside them](images/welcome.png)

A project inside another project's folder (say `Ideas\Bassline Project` in your album's folder) keeps its own history. The outer project's versions hold its files but never its history, and going back to an older version of the outer project leaves the inner project's history as it is.

To switch projects, click the project name at the top left. It lists the open project first, then the last 10 you opened, and **Open project folder…** for a new one. The **×** next to a project only takes it off the list: the folder and its history stay as they are. A project whose folder isn't there anymore (moved, renamed, deleted, or on a drive that isn't plugged in) shows **Not found**. Pick it and ReDAWnance asks what to do: **Relink…** to the folder it is in now (it only takes the folder that holds this same project's history, and that folder takes its place on the list), **Remove from list**, or **Cancel**. The project you had open stays open meanwhile.

### Find your projects

Lost track of where a song is, or moved projects from another computer? Click **Find projects on this computer…** on the start screen, or at the end of the project list at the top left.

- Before you search, it lists every project you've opened in ReDAWnance, not only the last 10.
- **Look in** suggests where projects usually are: beside the ones you know, your Music and Documents folders. **Choose a folder…** searches any other folder or drive.
- The search shows where it is looking and how many folders it has looked in; **Stop** ends it. It skips hidden folders and the system's and programs' own, and doesn't look inside a project it found.
- It finds projects with a history (**History**, then **Open**) and Live projects without one yet (**No history yet**, then **Start history**, which asks first, as opening any new project does).

Only folder names are read, and nothing leaves your computer.

A project's history lives in a hidden `.redawnance` folder inside the project folder. Move or copy the project folder, and its history goes with it.

### Your song's past, from Live's backups

Each time you save, Live keeps the set you saved over in the project's `Backup` folder, up to ten per set. On the first open, ReDAWnance turns them into saves, oldest first and dated when Live wrote them, before the Starting point. So the history doesn't start empty: you can see how the song got here, restore an earlier state, or name one as a version. Sets you later saved under another name (Save As) come along too, so the history can start with your first sketch.

![Saves from Live's Backup folder under the Starting point, one selected, with a note on what it holds](images/live-backups.png)

They are tagged **Live backup**. Live's backups keep only the set, so in these saves the samples and other files are as they were on the first open. A backup saved again with nothing changed, or one that can't be read, is left out. It happens once, on the first open: Live's backups after that are not needed, since ReDAWnance keeps every save itself.

## 2. Every save is kept

While ReDAWnance runs, each time you save your set in Live it keeps that save by itself, a few seconds later. It also works while ReDAWnance is minimized, behind Live, or closed to the tray (see [Running in the background](#running-in-the-background)).

- Saving again without changing anything keeps nothing.
- A set you saved while ReDAWnance wasn't running isn't kept as a save: the header shows it as changed, and your next save keeps it.
- Saves in a row fold into one line, like **2 saves since v1.0**. Click it to see each save; click its heading again, or the small ring in the graph, to fold it back.

![A run of saves opened, with one save selected and its "Name it as a version" offer](images/saves.png)

Select a save to see what changed in it. You can restore it or open it as a copy, just like a version. A moment worth keeping? Click **Name it as a version…** in its details: it gets a name after the version it came from (v1.0.1 after v1.0, say), and you can add a note. Nothing is copied again.

Don't want saves kept? Turn off **Keep every save** in [Settings](#settings). Then only the versions you save are kept.

### Changes you haven't saved yet

Live keeps unsaved changes only in memory, and it has no autosave: if it crashes, they're gone. ReDAWnance can't copy them either, because they aren't on disk yet. So it watches Live's window title, which gets a `*` while the set has unsaved changes. After 15 minutes it reminds you, with a notification from its icon in the tray, and again every 15 minutes while the changes stay unsaved, so a reminder you missed while away comes back.

Prefer not to think about it? In [Settings](#settings), turn on **Save for me when I pause** (experimental). ReDAWnance then presses Ctrl+S for you, but only when all of this holds:

- Live is the window you're working in, not behind another window, and no Live dialog is open. ReDAWnance never brings Live to the front.
- You've paused: no keyboard or mouse for a few seconds, so the keypress never mixes with your typing or a drag.
- The set has been saved before (not "Untitled") and belongs to the project open in ReDAWnance, so the save is kept in its history like any other: an unwanted save is just one more you can go back from.

When it can't save, you get the reminder instead, if **Remind me** is on too. Turn **Remind me** off and ReDAWnance stays quiet: it just saves the next time it can, for example when you come back to Live and pause. While you record, Live says it can't save just then and the recording goes on; ReDAWnance tries again later. **After** sets how long to wait, from 1 to 60 minutes: drag its fader or type the minutes. Turn both off and ReDAWnance doesn't watch Live at all. For now this works on Windows; on a Mac these settings aren't shown yet.

## 3. Save a version

1. Save your set in Live.
2. Click **Save version** (or press Ctrl+S, ⌘S on a Mac, in ReDAWnance).
3. Read what changed since your current version. The next name is filled in (v1.2 after v1.1): keep it or type your own, add a note, and save.

![The Save version dialog: what changed, the suggested name and a note](images/snapshot-dialog.png)

- If you undid your way back to an earlier version, the dialog says so ("Matches v1.0 again"): the set and the samples it plays are the same, though the settings inside plugins can't be compared.
- To put small fixes into the version you are on instead of making a new one, choose **Update v1.1 with these changes**. The version keeps its name, note and audio preview. **Undo update** in its details gives it its old files back.
- On the save you are on, **Save version** turns that save itself into the version.
- If nothing changed on disk since the version you are on, the dialog says so: usually the set isn't saved in Live yet. Save it there and click **Check again**. To save the project, unchanged, as a new version on purpose, click **Save anyway**.

## 4. Go back to a version

1. Save your set in Live.
2. Select a version and click **Restore this version…**, then confirm.
3. Click **Open in Ableton**. If Live asks whether to save the current set, choose **Don't Save**: otherwise the old set is written over the one you just restored.

![The Restore dialog, with the steps to follow when Live is open](images/restore-dialog.png)

Nothing is lost when you go back: whatever changed in the folder since the last save or version is kept as a save first. Restoring the version you are on throws away what changed since, and that is kept the same way. Going back changes every file at once or none: if the disk fills up or a file can't be written halfway, the project stays as it was and ReDAWnance says why.

### Discard changes

Don't want to keep what changed since the version you are on? Click **View changes** in the header, then **Discard changes…**. The project folder goes back exactly as that version was kept, and nothing new appears in the history.

- The dialog lists every file that is put back and every deleted file that comes back.
- New files (an export, a recording) stay, unless you tick them.
- Every file that is replaced or removed goes to the Recycle Bin first, so a slip can still be undone there.
- If Live has the set open, it still has your changes in memory. Click **Reopen in Ableton** and choose **Don't Save** when Live asks.

Changes you only made in Live and never saved aren't in any file, so ReDAWnance can't see them; closing the set in Live without saving discards those.

### Branches

After going back, your next version starts a new branch, drawn to the right of the line it came from. Its name tells you where it grew from:

| You are on | Next on the same line | First branch from it | Later branches from it |
|---|---|---|---|
| v1.5 | v1.6 | v1.5.1, then v1.5.2… | v1.5a, v1.5b… |
| a name without a number, like "test" | test.1, then test.2… | | test-a, test-b… |

Click **Rename** next to a branch to give it a name such as "half time" (an empty name brings back the automatic one). When a branch turns out to be the real song, click **Make main**: it becomes the main line, drawn first. No version changes, and making the other line main again undoes it.

## 5. Look at an old version without changing anything

Click **Save as copy…**. ReDAWnance suggests a name (`Night Drive Project v1.0`) and puts the copy next to your project folder; type another name, or click **Change…** to put it somewhere else. A name a folder can't have, or one already taken there, is pointed out as you type. Click **Save copy**: the version is written into that new folder, and your project folder stays exactly as it is. Then open the copy in Live straight away (if the set open in Live has unsaved changes, ReDAWnance reminds you to save it first: Live closes it to open the copy), or click **Open in ReDAWnance** to switch to it here: it gets a history of its own, starting with it as it is now.

On the version you are on, **Open in Ableton** opens the set in your project folder itself, not a copy.

## 6. Listen to a version

Export the mix from Live (File › Export Audio/Video) into the project's **Exports** folder (create it in Live's export dialog with **New Folder** the first time). ReDAWnance notices the new file once Live has finished writing it:

- If the set was saved in Live (no `*` in Live's title bar), the mix is attached to the version you are on by itself. A message says so, with **Undo**.
- If the set had unsaved changes, the mix sounds like no version ReDAWnance has, so it asks whether to attach it anyway. Save in Live before exporting, and it won't need to ask.
- If that version has audio already, or ReDAWnance can't tell which set Live has open (on a Mac, for now), it asks too. A question stays until you answer it.

The export folder is never part of a version: a mix there doesn't count as a change, isn't stored with your saves, and Restore and Discard never touch it.

Each project can have its own: **Project › Export folder…** shows where this project's mixes go, and **Choose folder…** picks another one, inside the project (`Mixes\Final`, say) or anywhere else (`D:\Bounces`). A folder inside the project is kept with the project, so it moves along with it and goes with a copy you share. One outside it is a place on your computer, so only your computer remembers it: on another computer, or after you move the project, it follows the default again until you choose. Tick **Use the same for my other projects** to make it your default too; **Use the default** puts a project back. With a folder outside the project, a mix is attached by itself only when Live's title shows a set of the project open here; otherwise ReDAWnance asks.

Exported somewhere else in the project folder? It is still noticed and attached, but there it is part of the project: the next save includes it. The first time, the message says so.

Rather attach audio yourself? Turn off **Attach mixes you export to their version** in [Settings](#settings) (each question has a **Settings** link too). Exports made while it is off are left alone, also after you turn it back on.

Exporting stems as well? The full mix (the file with the shortest name) is the one attached. To attach any other audio file, or one exported somewhere else, select the version and click **Attach audio file…** under **Audio preview**.

ReDAWnance keeps its own copy, so you can move or delete the export afterwards. Versions with a preview get a play button in the tree too. Only one preview plays at a time, and pressing play again continues where you paused.

![A version with an audio preview: the player in the details panel and the play button in the tree](images/version-with-preview.png)

The **⋮** button next to the player can replace the audio file, save a copy of it somewhere (to send the mix to someone, say), or remove it.

## 7. Notes

Click **Add a note** or **Edit note** under a version to write what you tried. Ctrl+Enter (⌘Return on a Mac) saves it.

## 8. Samples from outside the project

If your set uses samples from somewhere else (a sample library, Downloads, another project), the header shows **⚠ 3 samples outside the project**. Versions can't keep those files. Click the warning to see which ones, then use **File › Collect All and Save** in Live to copy them into the project. The next version then says `1 sample collected into the project`.

A linked folder or file in the project (a symlink, or a junction on Windows) counts as outside too: versions don't keep what it points to, and going back to a version leaves the link and its files as they are. To have versions keep those files, copy them into the project instead of linking them.

## 9. Free up space

| To | Use | What happens |
|---|---|---|
| Remove leftovers no version needs | **Project › Clean up history…** | Removes stored data that no version uses any more (replaced previews, half-finished saves). No version changes. |
| Remove audio no set uses | **Project › Unused audio…** | Lists audio files in the project folder that no set uses (often left behind by Consolidate) and moves the ones you leave ticked to the Recycle Bin. Plug-ins that load audio themselves aren't seen, so check the list. |
| Delete one version or save | **Delete this version…** in its details | You choose whether what came after it stays or goes too. The dialog shows how much space each choice frees. |
| Delete several at once | **Select** above the tree | Tick versions and saves, then **Delete**. **Esc** leaves without deleting. |
| Delete most saves | **Project › Delete saves…** | Opens Select with every save ticked: untick the ones to keep. |
| Thin out old saves | **Project › Tidy up saves…** | Keeps fewer saves the older they get (see below), after showing you what goes. |

![Select mode: one save ticked, and the bar that deletes it](images/delete-mode.png)

**Tidy up saves** keeps saves the way you'd remember them:

| How old | What stays |
|---|---|
| Up to a day | Every save |
| Up to a week | The newest save of each hour |
| Up to a month | The newest save of each day |
| Older | The newest save of each week |

Always kept: your versions, saves with a note or an audio preview, the save you are on, and the last save of each branch. **Review them first** shows the saves it would delete in Select mode, so you can untick any. Nothing is ever thinned by itself.

The version your project is on can't be deleted, and your project folder is never touched. When you no longer want versions of a song at all, **Project › Delete project history…** moves its whole history to the Recycle Bin (the Trash on a Mac); you confirm by typing *delete*.

## Settings

Click the faders button at the top right, next to **?**. It's always there, also before you open a project.

![The Settings window: keep every save, follow the project open in Ableton, what to do about unsaved changes in Ableton, keep running when the window is closed, start when you log in](images/settings.png)

| Setting | On | Off |
|---|---|---|
| **Keep every save** | Each save in Live is kept | Only the versions you save are kept |
| **Follow the project open in Ableton** | Open another song in Live and ReDAWnance switches to it, or offers to | ReDAWnance stays on its project |
| **Attach mixes you export to their version** | A mix you export is attached to the version you're on, or ReDAWnance asks | Exports are left alone; attach audio by hand with **Attach audio file…** |
| **Export folder** | Where the open project's mixes go (and where other projects' go, when it has its own). **Change…** opens **Project › Export folder…** | |
| **Remind me** (unsaved changes) | A notification from the tray once changes stay unsaved for the time below, and again each time it passes. With saving on too: only when ReDAWnance can't save for you | No reminders |
| **Save for me when I pause** (experimental) | ReDAWnance presses Ctrl+S for you once that time has passed (see [Changes you haven't saved yet](#changes-you-havent-saved-yet)) | You save yourself |
| **Keep running when the window is closed** | Closing the window leaves ReDAWnance in the tray, still keeping your saves | Closing quits; saves in Live aren't kept until you open ReDAWnance again |
| **Start when you log in** | ReDAWnance starts quietly each time you log in to the computer | You start ReDAWnance yourself |

**After** (shown while **Remind me** or **Save for me when I pause** is on): 1 to 60 minutes of unsaved changes. Drag the fader, or type the minutes and press Enter.

A switch or the fader changes at once; there is nothing to save. Close Settings with the **×** at the top right, Esc, or a click outside it. Your settings are yours on this computer and the same for every project. **Start when you log in** uses the system's own list of startup apps, so you can also turn it off there (on Windows: Task Manager › Startup apps). On Linux, which has no tray yet, **Keep running when the window is closed** isn't offered.

## Running in the background

Closing the window doesn't stop ReDAWnance: it keeps running in the tray, by the clock on Windows or in the menu bar on a Mac, and keeps your saves. The first time, a short notice says so. Would you rather have closing quit? Turn off **Keep running when the window is closed** in [Settings](#settings).

| To | Do this |
|---|---|
| Bring the window back | Click the ReDAWnance icon in the tray (on a Mac: click it, then **Open ReDAWnance**) |
| Quit ReDAWnance | Right-click the icon (on a Mac: click it), then **Quit ReDAWnance** |

Only one ReDAWnance runs at a time: starting it again brings back the window that's already open. On Linux there is no tray yet, so closing the window quits: Linux desktops don't agree on one tray (plain GNOME shows none at all), and Ableton Live doesn't run there anyway.

When **Follow the project open in Ableton** is on and you open another song in Live, ReDAWnance switches to it if it already keeps its versions. Otherwise a bar under the header offers **Switch to it** or **Start its history**; **×** stays on the current project.

## The Project menu

It sits next to **Save version**. In a narrow window it shrinks to **⋮** (point at it and it says "Project actions").

| Item | What it does |
|---|---|
| **Show in Explorer** (Finder on a Mac) | Opens the project folder, with its sets, samples and recordings |
| **Export folder…** | Where this project's mixes go (see [Listen to a version](#6-listen-to-a-version)) |
| **Clean up history…** | Frees space no version needs |
| **Unused audio…** | Audio files no set uses, to the Recycle Bin |
| **Tidy up saves…** | Thins out older saves |
| **Delete saves…** | Select mode with every save ticked |
| **Close project** | Back to the start screen; nothing on disk changes |
| **Delete project history…** | Stops keeping versions of this song |

![The Project menu](images/project-menu.png)

## Keyboard shortcuts

| Keys (Mac) | What they do |
|---|---|
| Ctrl+S (⌘S) | **Save version** |
| Ctrl+Enter (⌘Return) | Save the note you are writing |
| Esc | Close a dialog, or leave Select mode |

## Files Live keeps open

Live keeps new recordings and consolidated clips locked until the set is closed. The header then says **2 files in use**: point at it to see which, or click it for the list, each file with **Show in Explorer** (Finder on a Mac). You can still save versions: such files are marked **pending** and added by themselves as soon as Live lets go of them, when you close or switch the set, or the next time you open the project.

## If something goes wrong

ReDAWnance never fills a drive: before it copies anything into the history or your project folder (the project and Live's backups the first time, a version's new files, going back to a version, a copy, a mix) it checks there is room, and always leaves 1 GB free, so Live can still save your set. If there isn't, it copies nothing and says how much it needs; make room, or move the project to a drive with more space. A first copy of 10 GB or more is asked about first, with the room on the drive: if you opened a whole music folder by mistake, cancel and nothing is copied. Saving a mix somewhere you choose is like Save As in any program: it isn't held to the 1 GB, but a save that fails leaves no half-written file, and a file you chose to replace stays as it was.

Windows reads a path of at most 260 characters, unless long paths are turned on. If a file of the project lies deeper than that (long folder names inside long folder names, often from an unzip), ReDAWnance keeps and changes nothing and names the path, instead of saving a version without that file. Shorten some folder or file names on the way to it, or move the project folder closer to the top of the drive. Or, if you can sign in as an administrator, turn on Windows' **Enable Win32 long paths** setting: ReDAWnance then reads such paths too (check that Live loads those samples as well). When it is off, the message reminds you of it.

If the project folder disappears while it is open in ReDAWnance (its drive is disconnected, or, on a Mac, it is moved or renamed; Windows doesn't let you move a project ReDAWnance has open), ReDAWnance keeps and changes nothing: in place of the history it says the project **isn't available**. Plug the drive back in and the project carries on by itself; if it moved, click **Relink…** and choose the folder it is in now (ReDAWnance only takes the folder that holds this same project's history), or **Close project**, or **Remove from list** if you don't need it here anymore (nothing on disk changes). The same goes when another folder takes its place while it is open, or its hidden `.redawnance` folder is replaced: a copy you put there, or one put back from a backup or by a sync service. **Relink…** to the folder that is there now and ReDAWnance works with what it holds. If only the `.redawnance` folder is removed, the project folder is still there: **Start a new history** keeps versions of the project as it is now, from a new starting point. A project at the very top of a drive (`X:\`) is named by its drive. (On some external drives, formatted as FAT or exFAT, and some network drives, ReDAWnance notices another project taking its place, but not a copy of this same project: there, close the project before you swap its folder.)

Copying a project together with its `.redawnance` folder is fine: the copy opens with the same history and goes on from there, separately from the original.

If ReDAWnance can't read a folder in your project, it keeps and changes nothing until it can: a version without that folder's files would look complete but wasn't. The header then says **⚠ Can't check for changes** in place of where the project stands; click it to see which folder and why, and **Show the project in Explorer** to fix it there. Give your account access to the folder (or move it out of the project): the note goes away by itself once ReDAWnance can check again. Once ReDAWnance can read the project again, it keeps the latest save you made in Live.

A message about something that went wrong stays in the corner until you close it. Missed one, or closed it too soon? Choose **? › Recent problems**: the problems since you started ReDAWnance, newest first, each with its time, to **Copy** or **Report this…** (the report starts with the message written in).

ReDAWnance writes what it does to a log file. Choose **? › Open log folder** to find it. Which version of ReDAWnance you have is the last line of the **?** menu.

| System | Log folder |
|---|---|
| Windows | `%APPDATA%\ReDAWnance\logs` |
| macOS | `~/Library/Application Support/ReDAWnance/logs` |
| Linux | `~/.config/ReDAWnance/logs` |

The log has the names of your project's files, folders and versions, with your home folder shown as `~`, never the notes you write, and nothing is ever sent anywhere by itself.

To tell us about a problem:

1. Choose **? › Report a problem…**.
2. Write what you did and what went wrong, and add screenshots if they help.
3. Click **Save report**: a zip with your text, the screenshots, the logs and your app, system and Live versions goes to your Downloads folder.
4. Pick where to write the email (**Gmail**, **Outlook.com** or your **Email program**), drag the zip into the message and press Send.
