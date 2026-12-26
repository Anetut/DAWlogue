"""Runs inside Ableton Live: lets the DAWlogue test bot edit the open set.

It listens on this computer only (127.0.0.1) and knows only the commands in `_COMMANDS`; it never
runs code it is sent. One JSON object per line in, one JSON object per line out.
"""

import json
import socket

import Live
from _Framework.ControlSurface import ControlSurface

HOST = "127.0.0.1"
PORT = 9421


def create_instance(c_instance):
    return BotControlSurface(c_instance)


class BotControlSurface(ControlSurface):
    def __init__(self, c_instance):
        super().__init__(c_instance)
        self._client = None
        self._received = b""
        self._server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server.bind((HOST, PORT))
        self._server.listen(1)
        self._server.setblocking(False)
        self.log_message("DAWlogueBot listens on port %d" % PORT)

    def disconnect(self):
        self._drop_client()
        self._server.close()
        super().disconnect()

    def update_display(self):
        """Live calls this about ten times a second, on the only thread that may edit the set."""
        super().update_display()
        self._accept_client()
        for line in self._read_lines():
            self._reply(self._run(line))

    def _accept_client(self):
        try:
            client, _ = self._server.accept()
        except OSError:
            return
        self._drop_client()
        client.setblocking(False)
        self._client = client

    def _read_lines(self):
        if self._client is None:
            return []
        try:
            data = self._client.recv(65536)
        except BlockingIOError:
            return []
        except OSError:
            data = b""
        if not data:
            self._drop_client()
            return []
        *lines, self._received = (self._received + data).split(b"\n")
        return lines

    def _reply(self, answer):
        if self._client is None:
            return
        try:
            self._client.sendall(json.dumps(answer).encode("utf-8") + b"\n")
        except OSError:
            self._drop_client()

    def _drop_client(self):
        if self._client is not None:
            self._client.close()
        self._client = None
        self._received = b""

    def _run(self, line):
        try:
            request = json.loads(line)
            command = _COMMANDS[request["command"]]
            return {"ok": True, "result": command(self.song(), **request.get("arguments", {}))}
        except Exception as error:  # the bot reports it; Live must keep running
            return {"ok": False, "error": "%s: %s" % (type(error).__name__, error)}


def _describe_set(song):
    app = Live.Application.get_application()
    return {
        "liveVersion": "%d.%d.%d"
        % (app.get_major_version(), app.get_minor_version(), app.get_bugfix_version()),
        "filePath": getattr(song, "file_path", None),
        "tempo": song.tempo,
        "tracks": [
            {
                "name": track.name,
                "isMidi": track.has_midi_input,
                "volume": track.mixer_device.volume.value,
                "clips": sum(slot.has_clip for slot in track.clip_slots),
                "devices": [device.name for device in track.devices],
            }
            for track in song.tracks
        ],
        "scenes": len(song.scenes),
        "openDialogs": app.open_dialog_count,
        "dialogMessage": app.current_dialog_message if app.open_dialog_count else "",
    }


def _set_tempo(song, bpm):
    song.tempo = bpm


def _add_midi_track(song, name):
    song.create_midi_track(-1)
    song.tracks[-1].name = name
    return len(song.tracks) - 1


def _rename_track(song, index, name):
    song.tracks[index].name = name


def _set_volume(song, index, value):
    song.tracks[index].mixer_device.volume.value = value


def _add_midi_clip(song, track, scene, length, notes):
    """`notes`: a list of [pitch, start, duration, velocity], times in beats."""
    slot = song.tracks[track].clip_slots[scene]
    slot.create_clip(length)
    slot.clip.add_new_notes(
        tuple(
            Live.Clip.MidiNoteSpecification(
                pitch=pitch, start_time=start, duration=duration, velocity=velocity
            )
            for pitch, start, duration, velocity in notes
        )
    )


def _undo(song):
    song.undo()


_COMMANDS = {
    "describe_set": _describe_set,
    "set_tempo": _set_tempo,
    "add_midi_track": _add_midi_track,
    "rename_track": _rename_track,
    "set_volume": _set_volume,
    "add_midi_clip": _add_midi_clip,
    "undo": _undo,
}
