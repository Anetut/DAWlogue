"""Build minimal Ableton Live Set XML and write it as a real gzipped .als file."""

import gzip
from pathlib import Path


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
) -> str:
    return f"""
      <{tag} Id="{track_id}">
        <Name><EffectiveName Value="{name}" /><UserName Value="{name}" /></Name>
        <DeviceChain>
          <Mixer><Speaker><Manual Value="{xml_bool(is_active)}" /></Speaker></Mixer>
          <MainSequencer><ClipSlotList>{clips_xml}</ClipSlotList></MainSequencer>
          <DeviceChain><Devices>{devices_xml}</Devices></DeviceChain>
        </DeviceChain>
      </{tag}>"""


def make_plugin_device_xml(plugin_name: str, state_buffer: str, preset_id: int = 2) -> str:
    return f"""
      <PluginDevice Id="1">
        <PluginDesc>
          <VstPluginInfo Id="0">
            <PlugName Value="{plugin_name}" />
            <Preset><VstPreset Id="{preset_id}"><Buffer>{state_buffer}</Buffer></VstPreset></Preset>
          </VstPluginInfo>
        </PluginDesc>
      </PluginDevice>"""


def make_native_device_xml(tag: str, is_on: bool = True) -> str:
    return f'<{tag} Id="1"><On><Manual Value="{xml_bool(is_on)}" /></On></{tag}>'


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
