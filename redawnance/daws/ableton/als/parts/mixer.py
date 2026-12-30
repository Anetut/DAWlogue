"""Read a track's static mixer settings: volume, pan and sends."""

import xml.etree.ElementTree as ElementTree

from redawnance.core.models.project_summary import MixerSummary
from redawnance.daws.ableton.als.xml_values import float_at


def summarize_mixer(
    track_element: ElementTree.Element, automated_target_ids: frozenset[str] = frozenset()
) -> MixerSummary:
    """Automated settings come back as None: their stored value is not what you hear."""
    mixer = track_element.find("DeviceChain/Mixer")
    if mixer is None:
        return MixerSummary()
    sends = mixer.findall("Sends/TrackSendHolder/Send")
    return MixerSummary(
        volume=_read_static_value(mixer.find("Volume"), automated_target_ids),
        pan=_read_static_value(mixer.find("Pan"), automated_target_ids),
        sends=tuple(_read_static_value(send, automated_target_ids) for send in sends),
    )


def _read_static_value(
    parameter: ElementTree.Element | None, automated_target_ids: frozenset[str]
) -> float | None:
    if parameter is None:
        return None
    target = parameter.find("AutomationTarget")
    if target is not None and target.get("Id") in automated_target_ids:
        return None
    return float_at(parameter, "Manual")
