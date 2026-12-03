"""Display names for Ableton's built-in devices, whose XML tags differ from their UI names."""

import re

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


def display_name_for_device_tag(xml_tag: str) -> str:
    """ "Eq8" → "EQ Eight"; unknown tags are split at camel-case boundaries ("SaturatorX" → ...)."""
    if xml_tag in _DISPLAY_NAME_BY_XML_TAG:
        return _DISPLAY_NAME_BY_XML_TAG[xml_tag]
    return _CAMEL_CASE_BOUNDARY.sub(" ", xml_tag)
