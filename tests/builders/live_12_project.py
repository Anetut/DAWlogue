"""A real Ableton Live 12 project, replayed save by save, for tests against sets Live wrote.

The sets in tests/fixtures/live_12_project/saves/ were made in Live 12.4.16 Standard on Windows,
saved one after the other in the same project:

1. a new set: MIDI track '1-MIDI', '2-MIDI' and audio tracks '3-Audio', '4-Audio', 120 BPM
2. a clip with 4 notes on '1-MIDI'
3. "v1": '1-MIDI' renamed '1-Kuti Keys' with Kuti Keys and Sloppy Delay, the other tracks
   replaced by '2-tone-a' (tone-a.wav, EQ Eight, Envelope Follower), locator 'Intro'
4. "v2": 128 BPM, '1-Kuti Keys' renamed 'Lead' with Reverb added, its devices' knobs turned and 2
   notes added; '2-tone-a' deactivated, its EQ Eight off and its clip resized; new track
   '3-tone-c' (tone-c.wav, panned 9L); locator 'Drop'

Saves 3 and 4 were collected (File > Collect All and Save), so their samples are in the project.
"""

import shutil
from pathlib import Path

FIXTURE_FOLDER = Path(__file__).resolve().parent.parent / "fixtures" / "live_12_project"
SAVES = tuple(sorted((FIXTURE_FOLDER / "saves").glob("*.als")))
MAIN_SET_NAME = "Test.als"
# The sample each save brought into the project, as Collect All and Save copied it.
_SAMPLES_COLLECTED_AT_SAVE = {3: "Samples/Imported/tone-a.wav", 4: "Samples/Imported/tone-c.wav"}


def save_path(save_number: int) -> Path:
    """The .als of save 1 to 4."""
    return SAVES[save_number - 1]


class Live12Project:
    """`Test Project/` on disk, holding the set and samples as they were after a given save."""

    def __init__(self, root: Path) -> None:
        self.folder = root / "Test Project"
        self.folder.mkdir()

    def save(self, save_number: int) -> None:
        """Do what Live did on that save: rewrite the set and collect its new sample."""
        shutil.copyfile(save_path(save_number), self.folder / MAIN_SET_NAME)
        sample = _SAMPLES_COLLECTED_AT_SAVE.get(save_number)
        if sample is not None:
            (self.folder / sample).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(FIXTURE_FOLDER / sample, self.folder / sample)

    def read_file(self, relative_path: str) -> bytes:
        return (self.folder / relative_path).read_bytes()
