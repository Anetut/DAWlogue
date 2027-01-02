# ReDAWnance privacy notice

**In short: ReDAWnance keeps everything on your computer. It has no accounts, no analytics and no crash reporting, and it sends nothing over the internet.**

## What ReDAWnance stores, and where
- **Your project's history**, in a hidden `.redawnance` folder inside each project you open: copies of the project's files as they were in each version, the names and notes you give versions, the change summaries, and audio previews you attach. These are ordinary files, not encrypted: anyone who can open the project folder can read them.
- **App settings**, in `%APPDATA%\ReDAWnance` on Windows, `~/Library/Application Support/ReDAWnance` on macOS and `~/.config/ReDAWnance` on Linux: the folders of your last 10 projects and of every project you opened (for **Find projects**, which only reads folder names when you search), whether to reopen the last one, whether the details panel is collapsed, the export folders you chose outside your projects, a random name for each project's history (to recognise it if the project moves), which one-time hints you have already seen (such as the offer of the tour), and your choices in Settings.
- **A log file**, in the `logs` folder next to the settings: what the app did and any errors, including the names of your project files and folders and the names of your versions and branches. Paths show your home folder as `~` (`~\Music\Song Project`), since its name is usually your account name. It never holds the notes you write, what you write in a problem report, or the titles of other programs' windows. At most six files of 1 MB are kept; older lines are deleted automatically.
- **The tour's sample song**, only while the tour runs: a small demo project in your system's temporary folder, deleted when the tour ends. Your own projects are not touched.
- **Problem reports**, only when you make one with **? › Report a problem…**: a zip in your Downloads folder with what you wrote, the screenshots you added, the log files (with your home folder as `~`, also in lines older versions wrote in full), and the versions of the app, your system and Ableton Live. It stays there until you delete it.
- **Nothing about your other programs.** To notice unsaved changes in Ableton Live (on Windows), ReDAWnance looks every few seconds at the titles of the open windows, which window is active, and how long since you last used the keyboard or mouse. It uses them only to find Live's window and its `*`, and keeps or logs none of them. With **Save for me when I pause** on, it presses Ctrl+S in Live for you; it never types anything else. Turn off both **Remind me** and **Save for me when I pause** in Settings and it doesn't look at all.

## What ReDAWnance sends
Nothing. The app does not connect to the internet. To play audio previews it runs a small server that only accepts connections from your own computer (127.0.0.1) and only with a secret that changes every time the app starts.

The app's window is drawn by a component of your operating system (Microsoft Edge WebView2 on Windows, WebKit on macOS and Linux). ReDAWnance only shows its own built-in pages in it, never web pages, but that component follows the privacy settings of its maker and your system.

## Sharing
Data leaves your computer only when you move it yourself: for example when you copy a project folder (its `.redawnance` history goes with it), use **Download preview…**, or send someone your log file. If the project folder is in a folder that a sync service keeps (Dropbox, OneDrive, iCloud Drive, Google Drive), that service uploads the `.redawnance` history with the rest of the project, as it would any file there. **Report a problem…** opens a new email to the app's report address in Gmail or Outlook.com in your browser, or in your email program, whichever you choose; it is sent only if you press Send, with only what you attach.

## Removing your data
- **One version or unused data:** **Delete this version…** or **Project › Clean up history…** in the app.
- **A project's whole history:** **Project › Delete project history…**, or several projects at once with **Delete histories…** in **Find projects**. The history goes to the Recycle Bin (the Trash on a Mac). You can also delete the hidden `.redawnance` folder yourself. Your project's own files are not affected either way.
- **Settings and logs:** delete the `ReDAWnance` folder listed above. On Windows, uninstalling ReDAWnance asks whether to remove them; it never touches your projects or their history.

## Changes
If a future version ever needs to connect to the internet, for example to check for updates, this notice will say so first, and the change will be in the app's release notes.

## Contact
aneta.suletea@gmail.com
