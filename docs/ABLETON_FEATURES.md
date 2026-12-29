# What the change summary understands

Every version and save keeps your **whole project**, so restoring always brings back everything, whether or not it is listed here. This page is only about what the change summary can **describe in words**, like "Tempo 120 → 124 BPM". Anything not described still shows up as "Files: 1 modified".

Tested with sets from Live 10.1 and Live 12.4.

## Described today

| Ableton feature | Example line |
|---|---|
| Tempo, time signature | `Tempo 120 → 124 BPM` |
| Locators (arrangement markers): added, removed, renamed, moved | `Locator 'Drop' moved from bar 9 to bar 13` |
| Tracks added, removed, renamed | `Added MIDI track 'Keys'` |
| Track on/off (activator) | `Deactivated track 'Drums'` |
| Track colors | `'Vox': color changed` |
| Devices added or removed | `'Bass': added EQ Eight` |
| Device settings, built-in and plugins (that they changed, not what) | `'Lead': EQ Eight settings changed` |
| Device on/off | `'Bass': EQ Eight turned off` |
| Mixer volume, pan, sends (named after their return track) | `'Vox': volume -3.0 → -6.0 dB`, `'Vox': pan C → 25L`, `'Vox': send to 'A-Reverb' -inf → -12.0 dB` |
| Number of clips, deactivated clips | `'Vox': clips 4 → 6` |
| Clips moved or resized in the arrangement | `'Drums': 2 clips moved or resized` |
| Clip edits: gain, transpose, warp markers | `'Vox': gain changed on 1 clip` |
| Consolidated clips (Ctrl+J) | `'Drums': 2 clips consolidated into 1` |
| MIDI notes | `'Keys': notes 12 added, 3 removed` |
| Arrangement automation, per parameter | `'Lead': automation changed: Reverb: Room Size` |
| Samples used | `2 new samples used` |
| Project files | `Files: 1 added, 3 modified` |

A few details:
- **Notes:** an edited note (moved, longer, louder) counts as one removed and one added.
- **Clips** are counted, not named. Live renumbers clips on some saves, so the summary can say how many moved, not which.
- **Consolidate** is recognised when the new clip covers the old ones and either plays a sample from Live's `Samples/Processed/Consolidate` folder (audio) or plays exactly the same notes at the same song positions (MIDI). Clips merged any other way are reported as clips removed and resized. Snapshots made before 0.10.0 lack the MIDI details, so only audio is recognised there.
- **Tracks with the same name** are told apart by type, then by their order in Live: `'Bass' (group)`, `'Right' (audio 2)`.
- **Automated settings:** a mixer setting or device parameter that is automated is described by its automation line, not as a settings change.

## Later

Automation inside clips (clip envelopes), take lanes (Live 12 comping), clip colors, which group a track is in, track routing, frozen tracks.

## Ignored on purpose

Solo, arm, folded tracks, zoom, scroll, selection, playhead position and which view is open. Live saves these on almost every click, so listing them would bury the real changes. Live also renumbers its internal ids on every save. So a set saved again with only such differences (after an undo and a redo, say) shows as `Saved again in Live, but nothing the app tracks changed`, and the header says `saved again, nothing tracked changed` instead of "Modified".
