# What the change summary understands

Every version and save keeps your **whole project**, so restoring always brings back everything, whether or not it is listed here. This page is only about what **What changed** can put into words, like "Tempo 120 → 124 BPM". A change it can't describe still shows, as a file that changed.

Tested with sets from Live 10.1 and Live 12.4.

## How What changed is laid out

A version's details list its changes in groups:

- **Song**: tempo, time signature, locators.
- **Tracks**: tracks added or removed.
- **One heading per changed track**, named after it (`Lead`), with what changed on it underneath.
- **Samples and files**: samples used, and the project's files.

## Described today

| Ableton feature | Where | Example line |
|---|---|---|
| Tempo, time signature | Song | `Tempo 120 → 124 BPM` |
| Locators (arrangement markers): added, removed, renamed, moved | Song | `Locator 'Drop' moved from bar 9 to bar 13` |
| Tracks added, removed | Tracks | `Added MIDI track 'Keys'` |
| Track renamed | the track | `Renamed from '1-MIDI'` |
| Track on/off (activator) | the track | `Deactivated` |
| Track color | the track | `Color changed` |
| Devices added or removed | the track | `Added EQ Eight` |
| Device settings, built-in and plug-ins (that they changed, not what) | the track | `EQ Eight settings changed` |
| Device on/off | the track | `EQ Eight turned off` |
| Mixer volume, pan, sends (named after their return track) | the track | `Volume -3.0 → -6.0 dB`, `Pan C → 25L`, `Send to 'A-Reverb' -inf → -12.0 dB` |
| Number of clips, deactivated clips | the track | `Clips 4 → 6` |
| Clips moved or resized in the arrangement | the track | `2 clips moved or resized` |
| Clip edits: gain, transpose, warp markers | the track | `Gain changed on 1 clip` |
| Consolidated clips (Ctrl+J) | the track | `2 clips consolidated into 1` |
| MIDI notes | the track | `Notes 12 added, 3 removed` |
| Arrangement automation, per parameter | the track | `Automation changed: Reverb: Room Size` |
| Samples used | Samples and files | `2 new samples used`, `1 sample no longer used` |
| Project files | Samples and files | `Files: 1 added, 3 modified` |

A few details:

- **Notes:** an edited note (moved, longer, louder) counts as one removed and one added.
- **Clips** are counted, not named. Live renumbers clips on some saves, so the summary can say how many moved, not which.
- **Consolidate** is recognised when the new clip covers the old ones and either plays a sample from Live's `Samples/Processed/Consolidate` folder (audio) or plays exactly the same notes at the same song positions (MIDI). Clips merged any other way show as clips removed and resized.
- **Tracks with the same name** are told apart by type, then by their order in Live: `Bass (group)`, `Right (audio 2)`.
- **Automated settings:** a mixer setting or device parameter that is automated is described by its automation line, not as a settings change.

## Later

Automation inside clips (clip envelopes), take lanes (Live 12 comping), clip colors, which group a track is in, track routing, frozen tracks.

## Left out on purpose

Solo, arm, folded tracks, zoom, scroll, selection, playhead position and which view is open. Live saves these on almost every click, so listing them would bury the real changes, and Live also renumbers its internal ids on every save. A set saved again with only such differences (after an undo and a redo, say) shows `Set saved again, but nothing the app tracks changed`, and the header says `On v1.1 · saved again, nothing changed`.
