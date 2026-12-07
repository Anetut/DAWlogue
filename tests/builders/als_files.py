"""Build minimal Ableton Live Set XML and write it as a real gzipped .als file."""

import gzip
from pathlib import Path

BEFORE_SONG_START_TIME = "-63072000"  # Live's time for a lane's value before the song starts

Note = tuple[int, float, float, int]  # pitch, time in the clip, length, velocity


def make_als_xml(
    tempo: float = 120,
    tracks_xml: str = "",
    creator: str = "Ableton Live 12.1",
    main_track_tag: str = "MainTrack",
    locators_xml: str = "",
) -> str:
    """A minimal Live Set document with the elements our extractor reads."""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<Ableton MajorVersion="5" MinorVersion="12.0_12117" Creator="{creator}">
  <LiveSet>
    <Tracks>{tracks_xml}</Tracks>
    <{main_track_tag} Id="0">
      <Name><EffectiveName Value="Main" /><UserName Value="" /></Name>
      <DeviceChain>
        <Mixer>
          <Tempo><Manual Value="{tempo}" /></Tempo>
          <TimeSignature><Manual Value="201" /></TimeSignature>
        </Mixer>
        <DeviceChain><Devices /></DeviceChain>
      </DeviceChain>
    </{main_track_tag}>
    <Locators><Locators>{locators_xml}</Locators></Locators>
  </LiveSet>
</Ableton>"""


def make_track_xml(
    tag: str,
    track_id: int,
    name: str,
    devices_xml: str = "",
    clips_xml: str = "",
    is_active: bool = True,
    mixer_xml: str = "",
    envelopes_xml: str = "",
    arrangement_clips_xml: str = "",
    color_xml: str = "",
) -> str:
    """A track; `clips_xml` goes into session clip slots, `arrangement_clips_xml` into the song."""
    return f"""
      <{tag} Id="{track_id}">
        <Name><EffectiveName Value="{name}" /><UserName Value="{name}" /></Name>
        {color_xml}
        <AutomationEnvelopes><Envelopes>{envelopes_xml}</Envelopes></AutomationEnvelopes>
        <DeviceChain>
          <Mixer><Speaker><Manual Value="{xml_bool(is_active)}" /></Speaker>{mixer_xml}</Mixer>
          <MainSequencer>
            <ClipSlotList>{clips_xml}</ClipSlotList>
            <Sample><ArrangerAutomation><Events>{arrangement_clips_xml}</Events></ArrangerAutomation></Sample>
          </MainSequencer>
          <DeviceChain><Devices>{devices_xml}</Devices></DeviceChain>
        </DeviceChain>
      </{tag}>"""


def make_plugin_device_xml(
    plugin_name: str, state_buffer: str, preset_id: int = 2, parameters_xml: str = ""
) -> str:
    return f"""
      <PluginDevice Id="1">
        <ParameterList>{parameters_xml}</ParameterList>
        <PluginDesc>
          <VstPluginInfo Id="0">
            <PlugName Value="{plugin_name}" />
            <Preset><VstPreset Id="{preset_id}"><Buffer>{state_buffer}</Buffer></VstPreset></Preset>
          </VstPluginInfo>
        </PluginDesc>
      </PluginDevice>"""


def make_native_device_xml(tag: str, is_on: bool = True, parameters_xml: str = "") -> str:
    """A built-in device; its power button is a parameter too, as in Live."""
    power_xml = f'<On><Manual Value="{xml_bool(is_on)}" /><AutomationTarget Id="1" /></On>'
    return f'<{tag} Id="1">{power_xml}{parameters_xml}</{tag}>'


def make_parameter_xml(tag: str, target_id: int, value: float = 0) -> str:
    """An automatable parameter of a mixer or built-in device, e.g. <Volume> or <RoomSize>."""
    return f'<{tag}><Manual Value="{value}" /><AutomationTarget Id="{target_id}" /></{tag}>'


def make_plugin_parameter_xml(name: str, target_id: int, value: float = 0) -> str:
    return f"""
      <PluginFloatParameter Id="0">
        <ParameterName Value="{name}" />
        <ParameterValue>
          <Manual Value="{value}" /><AutomationTarget Id="{target_id}" />
        </ParameterValue>
      </PluginFloatParameter>"""


def make_send_parameters_xml(first_target_id: int, send_count: int, value: float = 0) -> str:
    """The mixer's sends, one per return track; their targets are numbered from first_target_id."""
    holders = "".join(
        f'<TrackSendHolder Id="{index}">'
        f"{make_parameter_xml('Send', first_target_id + index, value)}</TrackSendHolder>"
        for index in range(send_count)
    )
    return f"<Sends>{holders}</Sends>"


def make_automation_envelope_xml(
    target_id: int, breakpoints: tuple[tuple[float, float], ...], first_event_id: int = 0
) -> str:
    """A lane: Live's value-before-the-song event, then the breakpoints as (beat, value)."""
    events = f'<FloatEvent Id="{first_event_id}" Time="{BEFORE_SONG_START_TIME}" Value="0" />'
    events += "".join(
        f'<FloatEvent Id="{first_event_id + index}" Time="{time}" Value="{value}" />'
        for index, (time, value) in enumerate(breakpoints, start=1)
    )
    return f"""
      <AutomationEnvelope Id="0">
        <EnvelopeTarget><PointeeId Value="{target_id}" /></EnvelopeTarget>
        <Automation><Events>{events}</Events></Automation>
      </AutomationEnvelope>"""


def make_sample_clip_xml(
    sample_path: str,
    is_deactivated: bool = False,
    relative_path_type: int = 1,
    project_relative_path: str = "",
) -> str:
    """A session clip playing a sample; path type 3: in the project, 5 or 7: Ableton's library."""
    return f"""
      <AudioClip Id="0">
        <Disabled Value="{xml_bool(is_deactivated)}" />
        <SampleRef><FileRef>
          <RelativePathType Value="{relative_path_type}" /><Path Value="{sample_path}" />
          <RelativePath Value="{project_relative_path}" />
        </FileRef></SampleRef>
      </AudioClip>"""


def make_arrangement_audio_clip_xml(
    start: float,
    end: float,
    gain: float = 1,
    semitones: int = 0,
    cents: int = 0,
    warp_beats: tuple[float, ...] = (0,),
    clip_id: int = 0,
    sample_path: str = "Samples/Recorded/take.wav",
) -> str:
    markers = "".join(
        f'<WarpMarker Id="{clip_id + index}" SecTime="{index}" BeatTime="{beat}" />'
        for index, beat in enumerate(warp_beats)
    )
    return f"""
      <AudioClip Id="{clip_id}">
        <CurrentStart Value="{start}" /><CurrentEnd Value="{end}" />
        <PitchCoarse Value="{semitones}" /><PitchFine Value="{cents}" />
        <SampleVolume Value="{gain}" />
        <WarpMarkers>{markers}</WarpMarkers>
        <SampleRef><FileRef>
          <RelativePathType Value="3" /><RelativePath Value="{sample_path}" />
        </FileRef></SampleRef>
      </AudioClip>"""


def make_midi_clip_xml(
    notes: tuple[Note, ...],
    start: float = 0,
    end: float = 4,
    loop: tuple[float, float] | None = None,
    start_marker: float = 0,
) -> str:
    """A MIDI clip; notes are grouped per pitch into <KeyTrack>s, as Live stores them.

    `loop` (loop start, loop end in clip time) makes it a looped clip; otherwise it plays once from
    `start_marker`.
    """
    loop_start, loop_end = loop if loop else (start_marker, start_marker + end - start)
    key_tracks = "".join(
        f'<KeyTrack><MidiKey Value="{pitch}" /><Notes><MidiNoteEvent Time="{time}" '
        f'Duration="{length}" Velocity="{velocity}" NoteId="{index}" /></Notes></KeyTrack>'
        for index, (pitch, time, length, velocity) in enumerate(notes)
    )
    return f"""
      <MidiClip Id="0">
        <CurrentStart Value="{start}" /><CurrentEnd Value="{end}" />
        <Loop>
          <LoopStart Value="{loop_start}" /><LoopEnd Value="{loop_end}" />
          <StartRelative Value="{start_marker - loop_start if loop else 0}" />
          <LoopOn Value="{xml_bool(loop is not None)}" />
        </Loop>
        <Notes><KeyTracks>{key_tracks}</KeyTracks></Notes>
      </MidiClip>"""


def make_locator_xml(locator_id: int, name: str, time_beats: float) -> str:
    return f"""
      <Locator Id="{locator_id}">
        <Time Value="{time_beats}" /><Name Value="{name}" />
      </Locator>"""


def xml_bool(value: bool) -> str:
    return "true" if value else "false"


def write_als(path: Path, xml: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    # mtime=0: gzip would otherwise stamp the current second into the file, so the same set
    # saved twice would differ whenever a second boundary falls in between.
    with gzip.GzipFile(path, "wb", mtime=0) as als_file:
        als_file.write(xml.encode("utf-8"))
    return path
