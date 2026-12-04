"""Read a track's devices: their names, power buttons and, for plugins, a state fingerprint.

Built-in devices' XML tags differ from the names Live shows ("Eq8" is "EQ Eight"). Third-party
plugin state is an opaque binary blob: we can tell *that* it changed, not *how*.
"""

import hashlib
import re
import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.xml_values import is_switched_on, value_at
from ableton_vcs.core.models.project_summary import DeviceSummary

_PLUGIN_DEVICE_XML_TAGS = frozenset({"PluginDevice", "AuPluginDevice"})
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
_FINGERPRINT_LENGTH = 16


def summarize_devices(track_element: ElementTree.Element) -> list[DeviceSummary]:
    """The track's top-level devices, in chain order."""
    devices_element = track_element.find("DeviceChain/DeviceChain/Devices")
    if devices_element is None:
        return []
    return [_summarize_device(device_element) for device_element in devices_element]


def read_device_name(device_element: ElementTree.Element) -> str:
    """The name Live shows: the plugin's name, the user's rename, or the built-in device name."""
    if device_element.tag in _PLUGIN_DEVICE_XML_TAGS:
        return _read_plugin_name(device_element)
    user_name = value_at(device_element, "UserName")
    return user_name or _display_name_for_device_tag(device_element.tag)


def split_camel_case(xml_tag: str) -> str:
    """ "RoomSize" → "Room Size"."""
    return _CAMEL_CASE_BOUNDARY.sub(" ", xml_tag)


def _summarize_device(device_element: ElementTree.Element) -> DeviceSummary:
    is_plugin = device_element.tag in _PLUGIN_DEVICE_XML_TAGS
    return DeviceSummary(
        name=read_device_name(device_element),
        plugin_state_fingerprint=_fingerprint_plugin_state(device_element) if is_plugin else None,
        is_on=is_switched_on(device_element, "On/Manual"),
    )


def _display_name_for_device_tag(xml_tag: str) -> str:
    """ "Eq8" → "EQ Eight"; unknown tags are split at camel-case boundaries ("SaturatorX" → ...)."""
    if xml_tag in _DISPLAY_NAME_BY_XML_TAG:
        return _DISPLAY_NAME_BY_XML_TAG[xml_tag]
    return split_camel_case(xml_tag)


def _read_plugin_name(device_element: ElementTree.Element) -> str:
    for path in _PLUGIN_NAME_PATHS:
        plugin_name = value_at(device_element, path)
        if plugin_name:
            return plugin_name
    return "Unknown plugin"


def _fingerprint_plugin_state(device_element: ElementTree.Element) -> str:
    digest = hashlib.sha256()
    plugin_description = device_element.find("PluginDesc")
    if plugin_description is not None:
        for element in plugin_description.iter():
            digest.update(_describe_for_fingerprint(element).encode("utf-8"))
    return digest.hexdigest()[:_FINGERPRINT_LENGTH]


def _describe_for_fingerprint(element: ElementTree.Element) -> str:
    # Live renumbers internal object ids on every save; they say nothing about the plugin's
    # settings, and including them would report "settings changed" after every Ctrl+S.
    attributes = sorted((name, value) for name, value in element.attrib.items() if name != "Id")
    return f"<{element.tag} {attributes} {(element.text or '').strip()}>"
