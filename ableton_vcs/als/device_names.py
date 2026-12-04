"""Display names for devices: built-in devices' XML tags differ from their UI names."""

import re
import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.xml_values import value_at

PLUGIN_DEVICE_XML_TAGS = frozenset({"PluginDevice", "AuPluginDevice"})
_PLUGIN_NAME_PATHS = (
    "PluginDesc/VstPluginInfo/PlugName",
    "PluginDesc/Vst3PluginInfo/Name",
    "PluginDesc/AuPluginInfo/Name",
)

_DISPLAY_NAME_BY_XML_TAG = {
    "AudioEffectGroupDevice": "Audio Effect Rack",
    "AutoFilter": "Auto Filter",
    "AutoPan": "Auto Pan",
    "Compressor2": "Compressor",
    "Delay": "Delay",
    "DrumGroupDevice": "Drum Rack",
    "Eq8": "EQ Eight",
    "FilterEQ3": "EQ Three",
    "GlueCompressor": "Glue Compressor",
    "InstrumentGroupDevice": "Instrument Rack",
    "InstrumentVector": "Wavetable",
    "MidiEffectGroupDevice": "MIDI Effect Rack",
    "MultiSampler": "Sampler",
    "MxDeviceAudioEffect": "Max Audio Effect",
    "MxDeviceInstrument": "Max Instrument",
    "MxDeviceMidiEffect": "Max MIDI Effect",
    "OriginalSimpler": "Simpler",
    "Reverb": "Reverb",
    "StereoGain": "Utility",
}

_CAMEL_CASE_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


def read_device_name(device_element: ElementTree.Element) -> str:
    """The name Live shows: the plugin's name, the user's rename, or the built-in device name."""
    if device_element.tag in PLUGIN_DEVICE_XML_TAGS:
        return _read_plugin_name(device_element)
    user_name = value_at(device_element, "UserName")
    return user_name or display_name_for_device_tag(device_element.tag)


def display_name_for_device_tag(xml_tag: str) -> str:
    """ "Eq8" → "EQ Eight"; unknown tags are split at camel-case boundaries ("SaturatorX" → ...)."""
    if xml_tag in _DISPLAY_NAME_BY_XML_TAG:
        return _DISPLAY_NAME_BY_XML_TAG[xml_tag]
    return split_camel_case(xml_tag)


def split_camel_case(xml_tag: str) -> str:
    """ "RoomSize" → "Room Size"."""
    return _CAMEL_CASE_BOUNDARY.sub(" ", xml_tag)


def _read_plugin_name(device_element: ElementTree.Element) -> str:
    for path in _PLUGIN_NAME_PATHS:
        plugin_name = value_at(device_element, path)
        if plugin_name:
            return plugin_name
    return "Unknown plugin"
