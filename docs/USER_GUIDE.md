# ReDAWnance user guide

ReDAWnance keeps every version of your Ableton songs, so you can try ideas without being afraid of losing what you had. Everything stays on your computer: nothing is uploaded, and you don't need an account.

Start with **Getting started**: it covers everyday use. The other groups are there when you need them.

## Getting started

### In short

![ReDAWnance with a song open: the history on the left, the selected version's details on the right](images/history.png)

| You do this | ReDAWnance does this |
|---|---|
| Open your project folder, once | Starts the song's history with the project as it is: the **Starting point** |
| Save your set in Live (Ctrl+S) | Keeps that save by itself, a few seconds later |
| Click **Save version** | Turns this moment into a named version: v1.0, v1.1… |
| Click **Restore this version…** | Puts your project folder back exactly as that version was |
| Change something after going back | Starts a new branch, so the line you came from stays as it was |

One rule to remember: ReDAWnance sees only what Live has saved to disk. Save your set in Live (Ctrl+S, ⌘S on a Mac) before you save a version or go back to one.

### Take the tour

A one-minute look around, on a sample song called Night Drive: it points at each part of the window, opens the menus and Settings, and says in a line what each does. Your own songs aren't touched, and the sample song is deleted when the tour ends.

- The start screen offers it the first time: **Take the tour**, or **Not now**.
- Start it again any time from **? › Take the tour**.
- Go on with **Next** or →, back with **Back** or ←. **Skip tour** or Esc ends it at any step.

When it ends, the project you had open comes back.

### What you see in the history

The history is a tree, newest at the top. The line on the left connects each version to the one it came from; a branch gets its own line, in its own colour.

| In the tree | What it is | How it gets there |
|---|---|---|
| **Starting point** (diamond) | Your project exactly as it was when ReDAWnance first opened it | By itself, once |
| **Save** (small dot, a time like 8:20 PM) | One save in Live | By itself, each time you save in Live |
| **Saves in a row** (a stack, "3 saves since v1.0") | Several saves one after another, folded into one row so the versions stand out. Click to open | By itself |
| **Version** (big dot, a name like v1.0) | A moment you named, with a note if you like | **Save version**, or **Name it as a version…** on a save |
| **Automatic version** (tagged ⚡ automatic) | Work not kept yet, saved just before you went back to an older version | By itself, only when **Keep every save** is off |

**You are here** marks the version or save your project folder matches right now. The header next to the project name says whether anything changed since: **On v1.1 · nothing changed on disk**, or **Changed on disk since v1.1** with a button to see what. ReDAWnance checks when you come back to its window and every 15 seconds.

Click any row to see its details on the right: everything that changed, in words. First the song (tempo, time signature, locators), then tracks added or removed, then each changed track, then samples and files. The first version has nothing before it, so it describes the whole project. The small round arrow beside the version's name folds the panel away; the arrow at the top of the thin strip brings it back.

[What the change summary understands](ABLETON_FEATURES.md) lists which changes ReDAWnance can put into words. Every version keeps your whole project either way.

### Open a project

The first time you start ReDAWnance, it shows how it works in three steps:

![The first start: a song's history drawn as a timeline, and three steps: open your project folder, save in Live as usual, name a moment and go back any time](images/first-start.png)

1. Click **Open project…** and pick the folder that holds your `.als` set.
2. The first time, ReDAWnance copies the whole project into its history (it shows how much while it does). That copy is the **Starting point**, so you can always get back to the song as it was.
3. Next time you start ReDAWnance, it opens the same project again.

![The start screen once you have projects: the same picture and steps, with your recent projects and the button to open a folder beside them](images/welcome.png)

A project's history lives in a hidden `.redawnance` folder inside the project folder. Move or copy the project folder, and its history goes with it. A project inside another project's folder (say `Ideas\Bassline Project` in your album's folder) keeps its own history, untouched by the outer one.

**Switching projects:** click the project name at the top left. It lists the open project, the last 10 you opened, and **Open project folder…** for a new one.

- The **×** next to a project only takes it off the list: the folder and its history stay.
- A project whose folder isn't there anymore (moved, renamed, deleted, or on an unplugged drive) shows **Not found**. Pick it and ReDAWnance asks: **Relink…** to where it is now (only the folder with this same history is taken, and it replaces the old entry), **Remove from list**, or **Cancel**. The project you had open stays open.

### Every save is kept

While ReDAWnance runs, each time you save your set in Live it keeps that save, a few seconds later. It works while ReDAWnance is minimized, behind Live, or closed to the tray (see [Running in the background](#running-in-the-background)).

- Saving again without changing anything keeps nothing.
- A set saved while ReDAWnance wasn't running isn't kept as a save: the header shows it as changed, and your next save keeps it.
- Saves in a row fold into one line, like **2 saves since v1.0**. Click it to see each save; click its heading again, or the small ring in the graph, to fold it back.

![A run of saves opened, with one save selected and its "Name it as a version" offer](images/saves.png)

Select a save to see what changed in it. You can restore it or save it as a copy, just like a version. A moment worth keeping? Click **Name it as a version…** in its details: it gets a name after the version it came from (v1.0.1 after v1.0, say), and you can add a note. Nothing is copied again.

Don't want saves kept? Turn off **Keep every save** in [Settings](#settings). Then only the versions you save are kept.

### Save a version

1. Save your set in Live.
2. Click **Save version** (or press Ctrl+S, ⌘S on a Mac, in ReDAWnance).
3. Read what changed. The next name is filled in (v1.2 after v1.1): keep it or type your own, add a note, and save.

![The Save version dialog: what changed, the suggested name and a note](images/snapshot-dialog.png)

- Undid your way back to an earlier version? The dialog says so ("Matches v1.0 again"): the set and its samples are the same, though settings inside plugins can't be compared.
- To put small fixes into the version you're on instead of making a new one, choose **Update v1.1 with these changes**. It keeps its name, note and audio preview. **Undo update** in its details gives it its old files back.
- On a save, **Save version** turns that save itself into the version.
- Nothing changed on disk since the version you're on? Usually the set isn't saved in Live yet: save it there and click **Check again**. To save an unchanged copy as a new version on purpose, click **Save anyway**.

### Go back to a version

1. Save your set in Live.
2. Select a version, click **Restore this version…**, and confirm.
3. Click **Open in Ableton**. If Live asks whether to save the current set, choose **Don't Save**: otherwise the old set is written over the one you just restored.

![The Restore dialog, with the steps to follow when Live is open](images/restore-dialog.png)

Nothing is lost when you go back: what changed since the last save or version is kept as a save first. Going back changes every file or none: if the disk fills up or a file can't be written, the project stays as it was and ReDAWnance says why.

Your next version after going back starts a new branch: see [Branches](#branches).

## More you can do

### Listen to a version

Export the mix from Live (File › Export Audio/Video) into the project's **Exports** folder (create it with **New Folder** in Live's export dialog the first time). ReDAWnance notices the new file once Live has finished writing it:

- If the set was saved in Live (no `*` in Live's title bar), the mix is attached to the version you're on by itself. A message says so, with **Undo**.
- If the set had unsaved changes, the mix sounds like no version ReDAWnance has, so it asks first. Save in Live before exporting and it won't need to.
- If that version has audio already, or ReDAWnance can't tell which set Live has open (on a Mac, for now), it asks too. A question stays until you answer it.

Versions with a preview get a play button in the tree too. Only one preview plays at a time, and pressing play again continues where you paused.

![A version with an audio preview: the player in the details panel and the play button in the tree](images/version-with-preview.png)

- Exporting stems as well? The full mix (the file with the shortest name) is the one attached.
- To attach any other audio file, select the version and click **Attach audio file…** under **Audio preview**.
- The **⋮** button next to the player can replace the audio file, save a copy of it (to send the mix to someone, say), or remove it.
- ReDAWnance keeps its own copy, so you can move or delete the export afterwards.
- Rather attach audio yourself? Turn off **Attach mixes you export to their version** in [Settings](#settings). Exports made while it's off are left alone.

### The export folder

The export folder is never part of a version: a mix there doesn't count as a change, isn't stored with your saves, and Restore and Discard never touch it.

**Project › Export folder…** shows where this project's mixes go, and **Choose folder…** picks another:

- Inside the project (`Mixes\Final`, say): it's kept with the project, so it moves with it and goes with a copy you share.
- Outside it (`D:\Bounces`, say): only this computer remembers it. On another computer, or after you move the project, the default applies again until you choose. A mix there is attached by itself only when Live's title shows a set of this project; otherwise ReDAWnance asks.
- **Use the same for my other projects** makes it your default too; **Use the default** puts a project back.

Exported somewhere else in the project folder? It's still noticed and attached, but there it's part of the project: the next save includes it. The first time, the message says so.

### Save a copy of a version

To look at an old version without changing your project:

1. Select the version and click **Save as copy…**.
2. ReDAWnance suggests a name (`Night Drive Project v1.0`) and puts the copy next to your project folder. Type another name, or click **Change…** to put it somewhere else. A name a folder can't have, or one already taken, is pointed out as you type.
3. Click **Save copy**. The version is written into the new folder; your project folder stays exactly as it is.
4. Open the copy in Live, or click **Open in ReDAWnance** to switch to it here: it gets a history of its own, starting now. If the set open in Live has unsaved changes, ReDAWnance reminds you to save it first, since Live closes it to open the copy.

On the version you're on, **Open in Ableton** opens the set in your project folder itself, not a copy.

### Branches

After going back, your next version starts a new branch, drawn to the right of the line it came from. Its name tells you where it grew from:

| You are on | Next on the same line | First branch from it | Later branches from it |
|---|---|---|---|
| v1.5 | v1.6 | v1.5.1, then v1.5.2… | v1.5a, v1.5b… |
| a name without a number, like "test" | test.1, then test.2… | | test-a, test-b… |

Click **Rename** next to a branch to give it a name such as "half time" (an empty name brings back the automatic one). When a branch turns out to be the real song, click **Make main**: it becomes the main line, drawn first. No version changes, and making the other line main again undoes it.

### Discard changes

Don't want to keep what changed since the version you're on? Click **View changes** in the header, then **Discard changes…**. The project folder goes back exactly as that version was kept, and nothing new appears in the history.

- The dialog lists every file that's put back and every deleted file that comes back.
- New files (an export, a recording) stay, unless you tick them.
- Files that are replaced or removed go to the Recycle Bin, so a slip can still be undone.
- If Live has the set open, it still has your changes in memory. Click **Reopen in Ableton** and choose **Don't Save** when Live asks.

Changes you only made in Live and never saved aren't in any file: closing the set in Live without saving discards those.

### Notes

Click **Add a note** or **Edit note** under a version to write what you tried. Ctrl+Enter (⌘Return on a Mac) saves it.

### Find your projects

Lost track of where a song is, or moved projects from another computer? Click **Find projects on this computer…** on the start screen, or at the end of the project list.

- Before you search, it lists every project you've ever opened in ReDAWnance.
- **Look in** suggests the usual places: beside the projects you know, your Music and Documents folders. **Choose a folder…** searches anywhere else.
- While it searches, it shows where it's looking; **Stop** ends it. It skips hidden and system folders, and doesn't look inside a project it found.
- It finds projects with a history (**History**, then **Open**) and Live projects without one yet (**No history yet**, then **Start history**).

Only folder names are read, and nothing leaves your computer.

To delete several histories at once, click **Delete histories…** under the list, tick the projects, then click **Delete histories…** again. You see each project's versions and size, and the total it frees; type *delete* to confirm. The histories go to the Recycle Bin (the Trash on a Mac), and the project folders don't change. A project open in another ReDAWnance window is left alone, and the one open here closes first.

### Your song's past, from Live's backups

Each time you save, Live keeps the set you saved over in the project's `Backup` folder, up to ten per set. On the first open, ReDAWnance turns them into saves before the Starting point, oldest first, dated when Live wrote them. So the history doesn't start empty: you can see how the song got here, restore an earlier state, or name one as a version. Sets you later saved under another name (Save As) come along too.

![Saves from Live's Backup folder under the Starting point, one selected, with a note on what it holds](images/live-backups.png)

They're tagged **Live backup**. Live's backups keep only the set, so in these saves the samples and other files are as they were on the first open. A backup with nothing changed, or one that can't be read, is left out. This happens once: after that, ReDAWnance keeps every save itself.

### Changes you haven't saved yet

Live keeps unsaved changes only in memory, and it has no autosave: if it crashes, they're gone. ReDAWnance can't copy them either, because they aren't on disk. So it watches Live's window title, which gets a `*` while the set has unsaved changes.

**Remind me** (on at first): after 15 minutes of unsaved changes you get a notification from the tray, and again every 15 minutes, so a reminder you missed comes back.

**Save for me when I pause** (experimental, off at first): ReDAWnance presses Ctrl+S for you, but only when all of this holds:

- Live is the window you're working in, with no Live dialog open. ReDAWnance never brings Live to the front.
- You've paused for a few seconds, so the keypress never mixes with your typing or a drag.
- The set has been saved before (not "Untitled") and belongs to the project open in ReDAWnance, so the save is kept like any other.

When it can't save, you get the reminder instead, if **Remind me** is on. While you record, Live says it can't save just then and the recording goes on; ReDAWnance tries again later. **After** sets how long to wait, from 1 to 60 minutes. Turn both off and ReDAWnance doesn't watch Live at all. For now this works on Windows only.

## Keeping things tidy

### Free up space

| To | Use | What happens |
|---|---|---|
| Remove leftovers no version needs | **Project › Clean up history…** | Removes stored data no version uses anymore (replaced previews, half-finished saves). No version changes. |
| Remove audio no set uses | **Project › Unused audio…** | Lists audio files no set uses (often left behind by Consolidate) and moves the ones you leave ticked to the Recycle Bin. Audio that plug-ins load themselves isn't seen, so check the list. |
| Delete one version or save | **Delete this version…** in its details | You choose whether what came after it stays or goes too, and see how much space each choice frees. |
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

Always kept: your versions, saves with a note or an audio preview, the save you're on, and the last save of each branch. **Review them first** shows what would go in Select mode, so you can untick any. Nothing is ever thinned by itself.

The version your project is on can't be deleted, and your project folder is never touched. When you no longer want versions of a song at all, **Project › Delete project history…** moves its whole history to the Recycle Bin (the Trash on a Mac); you confirm by typing *delete*. For several songs at once, use **Delete histories…** in [Find your projects](#find-your-projects).

### Samples from outside the project

If your set uses samples from somewhere else (a sample library, Downloads, another project), the header shows **⚠ 3 samples outside the project**. Versions can't keep those files. Click the warning to see which ones, then use **File › Collect All and Save** in Live to copy them into the project. The next version says `1 sample collected into the project`.

A linked folder or file in the project (a symlink, or a junction on Windows) counts as outside too: versions don't keep what it points to. To have them kept, copy the files into the project instead of linking them.

### Files Live keeps open

Live keeps new recordings and consolidated clips locked until the set is closed. The header then says **2 files in use**: point at it to see which, or click it for the list, each with **Show in Explorer** (Finder on a Mac).

You can still save versions: such files are marked **pending** and added by themselves once Live lets go of them (when you close or switch the set, or next time you open the project).

## Settings and reference

### Settings

Click the faders button at the top right, next to **?**. It's always there, also before you open a project.

![The Settings window: keep every save, follow the project open in Ableton, what to do about unsaved changes in Ableton, keep running when the window is closed, start when you log in](images/settings.png)

| Setting | On | Off |
|---|---|---|
| **Keep every save** | Each save in Live is kept | Only the versions you save are kept |
| **Follow the project open in Ableton** | Open another song in Live and ReDAWnance switches to it, or asks | ReDAWnance stays on its project |
| **Attach mixes you export to their version** | A mix you export is attached to the version you're on, or ReDAWnance asks | Exports are left alone; attach audio with **Attach audio file…** |
| **Export folder** | Where the open project's mixes go, and other projects' by default. **Change…** opens **Project › Export folder…** | |
| **Remind me** (unsaved changes) | A notification once changes stay unsaved for the time below, and again each time it passes. With saving on too: only when ReDAWnance can't save for you | No reminders |
| **Save for me when I pause** (experimental) | ReDAWnance presses Ctrl+S for you once that time has passed (see [Changes you haven't saved yet](#changes-you-havent-saved-yet)) | You save yourself |
| **Keep running when the window is closed** | Closing the window leaves ReDAWnance in the tray, still keeping your saves | Closing quits; saves aren't kept until you open ReDAWnance again |
| **Start when you log in** | ReDAWnance starts quietly when you log in | You start ReDAWnance yourself |

**After** (shown while **Remind me** or **Save for me when I pause** is on): 1 to 60 minutes of unsaved changes. Drag the fader, or type the minutes and press Enter.

Changes apply at once; there's nothing to save. Close Settings with the **×**, Esc, or a click outside it. These settings are for this computer, the same for every project. **Start when you log in** uses the system's own list of startup apps, so you can also turn it off there (on Windows: Task Manager › Startup apps). On Linux, which has no tray yet, **Keep running when the window is closed** isn't offered.

### Running in the background

Closing the window doesn't stop ReDAWnance: it keeps running in the tray (by the clock on Windows, in the menu bar on a Mac) and keeps your saves. The first time, a short notice says so. To have closing quit instead, turn off **Keep running when the window is closed** in [Settings](#settings).

| To | Do this |
|---|---|
| Bring the window back | Click the ReDAWnance icon in the tray (on a Mac: click it, then **Open ReDAWnance**) |
| Quit ReDAWnance | Right-click the icon (on a Mac: click it), then **Quit ReDAWnance** |

Only one ReDAWnance runs at a time: starting it again brings back the window that's already open. On Linux there's no tray yet, so closing the window quits: Linux desktops don't agree on one tray, and Ableton Live doesn't run there anyway.

When **Follow the project open in Ableton** is on and you open another song in Live, ReDAWnance switches to it if it already keeps its versions. Otherwise a bar under the header offers **Switch to it** or **Start its history**; **×** stays on the current project.

### The Project menu

It sits next to **Save version**. In a narrow window it shrinks to **⋮** (point at it and it says "Project actions").

| Item | What it does |
|---|---|
| **Show in Explorer** (Finder on a Mac) | Opens the project folder |
| **Export folder…** | Where this project's mixes go (see [The export folder](#the-export-folder)) |
| **Clean up history…** | Frees space no version needs |
| **Unused audio…** | Audio files no set uses, to the Recycle Bin |
| **Tidy up saves…** | Thins out older saves |
| **Delete saves…** | Select mode with every save ticked |
| **Close project** | Back to the start screen; nothing on disk changes |
| **Delete project history…** | Stops keeping versions of this song |

![The Project menu](images/project-menu.png)

### Keyboard shortcuts

| Keys (Mac) | What they do |
|---|---|
| Ctrl+S (⌘S) | **Save version** |
| Ctrl+Enter (⌘Return) | Save the note you're writing |
| Esc | Close a dialog, or leave Select mode |

## If something goes wrong

### Not enough space

ReDAWnance never fills a drive. Before it copies anything (the first copy of a project, a version's new files, going back, a copy, a mix), it checks there's room and always leaves 1 GB free, so Live can still save your set.

If there isn't room, it copies nothing and says how much it needs: free up space, or move the project to a bigger drive. A first copy of 10 GB or more is asked about first: if you opened a whole music folder by mistake, cancel and nothing is copied.

### A path that's too long

Windows reads paths of at most 260 characters unless long paths are turned on. If a file lies deeper than that (often after an unzip), ReDAWnance keeps and changes nothing and names the path. To fix it:

- Shorten some folder or file names on the way to it.
- Move the project closer to the top of the drive.
- Or, as an administrator, turn on Windows' **Enable Win32 long paths** setting (then check that Live loads those samples too).

### The project folder disappeared

If the drive is unplugged, or (on a Mac) the folder is moved or renamed while open, ReDAWnance keeps and changes nothing and shows that the project **isn't available**:

- Plug the drive back in and the project carries on by itself.
- If it moved, click **Relink…** and choose where it is now (only the folder with this same history is taken).
- Or click **Close project**, or **Remove from list** if you don't need it here anymore. Nothing on disk changes.

The same happens when another folder takes its place (a copy, a backup, a sync service): **Relink…** to the folder that's there now. If only the hidden `.redawnance` folder was removed, **Start a new history** keeps versions of the project as it is now. On some external drives (FAT or exFAT) and network drives, ReDAWnance notices another project taking its place, but not a copy of this same one: there, close the project before you swap its folder.

Copying a project together with its `.redawnance` folder is fine: the copy opens with the same history and goes on separately from the original.

### A folder that can't be read

ReDAWnance keeps and changes nothing until it can read it, because a version without that folder's files would look complete but wouldn't be. The header says **⚠ Can't check for changes**: click it to see which folder and why, and **Show the project in Explorer** to fix it. Once the folder can be read again, the note goes away by itself and your latest save in Live is kept.

### Recent problems and the log

An error message stays in the corner until you close it. Closed one too soon? **? › Recent problems** lists the problems since you started ReDAWnance, newest first, each with its time, to **Copy** or **Report this…**.

ReDAWnance writes what it does to a log file: **? › Open log folder** finds it. The last line of the **?** menu shows which version you have.

| System | Log folder |
|---|---|
| Windows | `%APPDATA%\ReDAWnance\logs` |
| macOS | `~/Library/Application Support/ReDAWnance/logs` |
| Linux | `~/.config/ReDAWnance/logs` |

The log has the names of your project's files, folders and versions (your home folder shown as `~`), never the notes you write. Nothing is ever sent anywhere by itself.

### Reporting a problem

1. Choose **? › Report a problem…**.
2. Write what you did and what went wrong, and add screenshots if they help.
3. Click **Save report**: a zip with your text, the screenshots, the logs and your app, system and Live versions goes to your Downloads folder.
4. Pick where to write the email (**Gmail**, **Outlook.com** or your **Email program**), drag the zip into the message and press Send.

## Questions

### Does ReDAWnance change my sets?

No. It reads your project and keeps copies in the hidden `.redawnance` folder. It writes to your project only when you ask it to: **Restore this version…**, **Discard changes…**, moving unused audio to the Recycle Bin, or, if you turn it on, pressing Ctrl+S in Live for you ([Changes you haven't saved yet](#changes-you-havent-saved-yet)).

### Which versions of Live does it work with?

Ableton Live 10 and newer, in any edition (Intro, Standard, Suite, or Lite). ReDAWnance reads the `.als` sets Live saves; it doesn't need anything installed in Live.

### What about other music programs?

Only Ableton Live for now. Would you like ReDAWnance for the program you use? Tell us: **? › Report a problem…** writes an email to us, and it works for wishes too. Name your program, and we'll know which to look at first.

### How much disk space does the history take?

The first time, about as much as the project itself: everything is copied once. After that, each save or version stores only the files that changed, usually just the set, which is small. Samples that don't change are stored once, however many versions use them. [Free up space](#free-up-space) shows how to make room.

### Is anything uploaded? Does it need the internet?

No. Everything stays on your computer, and ReDAWnance works without an internet connection. A project's history moves only when you move or copy the project folder yourself.

### Can I keep projects in Dropbox, OneDrive or Google Drive?

Yes. The history lives inside the project folder, so it syncs along with it. Two things to keep in mind:

- Don't work on the same project on two computers at once: the sync service can mix up the two.
- If the service keeps files online only, set the project folder to stay on this computer, so ReDAWnance and Live can read every file.

If a sync replaces the folder while it's open, ReDAWnance notices: see [The project folder disappeared](#the-project-folder-disappeared).

### Can I share a project, with its history, with someone else?

Yes: send the whole project folder, including the hidden `.redawnance` folder (zipping the folder keeps it). They open it in ReDAWnance and see every version. From then on, the two copies go on separately: ReDAWnance doesn't merge changes from two people.

### What happens to my histories if I uninstall?

They stay. Each history lives in its project folder, and uninstalling never touches it. The uninstaller only asks whether to remove ReDAWnance's own settings and logs. Install ReDAWnance again and open a project: its history is still there.

To remove the histories too, do it before you uninstall:

- In ReDAWnance, open **Find projects on this computer…**, click **Delete histories…**, tick the projects and confirm. Search your music folders first to find projects not listed there. The histories go to the Recycle Bin; the projects themselves stay. See [Find your projects](#find-your-projects).
- Or delete the hidden `.redawnance` folder inside each project folder yourself. To see hidden folders: in Explorer, **View › Show › Hidden items**; in Finder, ⌘⇧. (Command, Shift and the period key).

Then uninstall, and answer **Yes** when it asks whether to remove ReDAWnance's settings and logs.
