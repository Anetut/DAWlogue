"""Read a track's devices: their names, power buttons and a fingerprint of their settings.

Built-in devices' XML tags differ from the names Live shows ("Eq8" is "EQ Eight"). Their settings
are the parameters a user can automate: elements holding both a <Manual> value and an
<AutomationTarget>. Everything else in a device is view state (which panel is open) that changes
without the sound changing. Third-party plugins are judged the same way, by the parameters Live
shows for them. Their own saved state is an opaque binary blob that also changes without the sound
changing, so it only counts for a plugin that shows Live no parameters.
"""

import re
import xml.etree.ElementTree as ElementTree

from redawnance.core.models.project_summary import DeviceSummary
from redawnance.daws.ableton.als.fingerprints import describe_without_ids, fingerprint
from redawnance.daws.ableton.als.xml_values import is_switched_on, value_at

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


def summarize_devices(
    track_element: ElementTree.Element, automated_target_ids: frozenset[str] = frozenset()
) -> list[DeviceSummary]:
    """The track's top-level devices, in chain order.

    Parameters in `automated_target_ids` are left out of the settings fingerprint: their value is
    wherever the automation last left it.
    """
    devices_element = track_element.find("DeviceChain/DeviceChain/Devices")
    if devices_element is None:
        return []
    return [_summarize_device(device, automated_target_ids) for device in devices_element]


def read_device_name(device_element: ElementTree.Element) -> str:
    """The name Live shows: the plugin's name, the user's rename, or the built-in device name."""
    if device_element.tag in _PLUGIN_DEVICE_XML_TAGS:
        return _read_plugin_name(device_element)
    user_name = value_at(device_element, "UserName")
    return user_name or _display_name_for_device_tag(device_element.tag)


def split_camel_case(xml_tag: str) -> str:
    """ "RoomSize" → "Room Size"."""
    return _CAMEL_CASE_BOUNDARY.sub(" ", xml_tag)


def _summarize_device(
    device_element: ElementTree.Element, automated_target_ids: frozenset[str]
) -> DeviceSummary:
    if device_element.tag in _PLUGIN_DEVICE_XML_TAGS:
        settings_fingerprint = _fingerprint_plugin(device_element, automated_target_ids)
    else:
        settings_fingerprint = _fingerprint_parameters(device_element, automated_target_ids)
    return DeviceSummary(
        name=read_device_name(device_element),
        settings_fingerprint=settings_fingerprint,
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


def _fingerprint_plugin(
    device_element: ElementTree.Element, automated_target_ids: frozenset[str]
) -> str:
    """The values of the plugin's parameters, or its saved state when Live shows none.

    The saved state changes without the sound changing: Addictive Drums 2 stores in it whether its
    built-in audio recorder is running, which flips whenever the song plays or stops.
    """
    parameter_list = device_element.find("ParameterList")
    if parameter_list is None or len(parameter_list) == 0:
        return _fingerprint_plugin_state(device_element)
    return _fingerprint_parameters(parameter_list, automated_target_ids)


def _fingerprint_plugin_state(device_element: ElementTree.Element) -> str:
    plugin_description = device_element.find("PluginDesc")
    elements = plugin_description.iter() if plugin_description is not None else iter(())
    return fingerprint(describe_without_ids(element) for element in elements)


def _fingerprint_parameters(
    device_element: ElementTree.Element, automated_target_ids: frozenset[str]
) -> str:
    """Every parameter value inside the device, nested rack devices included.

    The device's own power button is left out: turning it off is reported on its own.
    """
    power_button = device_element.find("On")
    return fingerprint(
        f"{parameter.tag}={value}"
        for parameter in device_element.iter()
        if parameter is not power_button
        and (value := value_at(parameter, "Manual")) is not None
        and (target := parameter.find("AutomationTarget")) is not None
        and target.get("Id") not in automated_target_ids
    )
