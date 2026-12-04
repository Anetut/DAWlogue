"""Build minimal Ableton Live Set XML and write it as a real gzipped .als file."""

import gzip
from pathlib import Path

BEFORE_SONG_START_TIME = "-63072000"  # Live's time for a lane's value before the song starts


def make_als_xml(
    tempo: float = 120,
    tracks_xml: str = "",
    creator: str = "Ableton Live 12.1",
    main_track_tag: str = "MainTrack",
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
) -> str:
    return f"""
      <{tag} Id="{track_id}">
        <Name><EffectiveName Value="{name}" /><UserName Value="{name}" /></Name>
        <AutomationEnvelopes><Envelopes>{envelopes_xml}</Envelopes></AutomationEnvelopes>
        <DeviceChain>
          <Mixer><Speaker><Manual Value="{xml_bool(is_active)}" /></Speaker>{mixer_xml}</Mixer>
          <MainSequencer><ClipSlotList>{clips_xml}</ClipSlotList></MainSequencer>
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
    return f'<{tag} Id="1"><On><Manual Value="{xml_bool(is_on)}" /></On>{parameters_xml}</{tag}>'


def make_parameter_xml(tag: str, target_id: int) -> str:
    """An automatable parameter of a mixer or built-in device, e.g. <Volume> or <RoomSize>."""
    return f'<{tag}><Manual Value="0" /><AutomationTarget Id="{target_id}" /></{tag}>'


def make_plugin_parameter_xml(name: str, target_id: int) -> str:
    return f"""
      <PluginFloatParameter Id="0">
        <ParameterName Value="{name}" />
        <ParameterValue><Manual Value="0" /><AutomationTarget Id="{target_id}" /></ParameterValue>
      </PluginFloatParameter>"""


def make_send_parameters_xml(first_target_id: int, send_count: int) -> str:
    """The mixer's sends, one per return track; their targets are numbered from first_target_id."""
    holders = "".join(
        f'<TrackSendHolder Id="{index}">{make_parameter_xml("Send", first_target_id + index)}'
        "</TrackSendHolder>"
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


def make_sample_clip_xml(sample_path: str, is_deactivated: bool = False) -> str:
    return f"""
      <AudioClip Id="0">
        <Disabled Value="{xml_bool(is_deactivated)}" />
        <SampleRef><FileRef><Path Value="{sample_path}" /></FileRef></SampleRef>
      </AudioClip>"""


def xml_bool(value: bool) -> str:
    return "true" if value else "false"


def write_als(path: Path, xml: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wb") as als_file:
        als_file.write(xml.encode("utf-8"))
    return path
