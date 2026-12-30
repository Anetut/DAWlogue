"""Read a track's arrangement automation: which parameters are automated, and with which curve.

Each lane is an <AutomationEnvelope> whose <PointeeId> names the <AutomationTarget Id="..."> of
the automated parameter. The target sits inside that parameter (Mixer/Volume, a device's RoomSize,
a plugin's ParameterValue), so walking up from it gives the parameter and device names.

Every lane starts with an event at a fixed time long before the song: the parameter's plain value.
Live also keeps such single-event lanes for parameters that are not automated (the main track's
tempo, for example), so a lane counts as automation only if it has an event inside the song.
"""

import xml.etree.ElementTree as ElementTree

from redawnance.core.models.project_summary import AutomationSummary
from redawnance.daws.ableton.als.fingerprints import describe_without_ids, fingerprint
from redawnance.daws.ableton.als.parts.devices import read_device_name, split_camel_case
from redawnance.daws.ableton.als.xml_values import value_at

_PARAMETER_NAME_BY_XML_TAG = {"Speaker": "Track On/Off"}
_BEFORE_SONG_START_TIME = "-63072000"

ParentMap = dict[ElementTree.Element, ElementTree.Element]


def find_automated_target_ids(track_element: ElementTree.Element) -> frozenset[str]:
    """The <AutomationTarget Id>s of the track's automated parameters.

    An automated parameter's stored value is just where the automation last left it, so readers
    of static settings (mixer, device settings) skip these; the automation lane covers them.
    """
    return frozenset(
        pointee_id
        for envelope in _envelopes_with_automation(track_element)
        if (pointee_id := value_at(envelope, "EnvelopeTarget/PointeeId")) is not None
    )


def summarize_track_automation(track_element: ElementTree.Element) -> list[AutomationSummary]:
    """One entry per automation lane; two lanes with the same name get " (2)", " (3)"…"""
    envelopes = _envelopes_with_automation(track_element)
    if not envelopes:
        return []
    parents = {child: parent for parent in track_element.iter() for child in parent}
    targets_by_id = {target.get("Id"): target for target in track_element.iter("AutomationTarget")}
    summaries = []
    seen_names: dict[str, int] = {}
    for envelope in envelopes:
        target = targets_by_id.get(value_at(envelope, "EnvelopeTarget/PointeeId"))
        name = _describe_parameter(target, parents) if target is not None else "Unknown parameter"
        seen_names[name] = seen_names.get(name, 0) + 1
        if seen_names[name] > 1:
            name = f"{name} ({seen_names[name]})"
        summaries.append(
            AutomationSummary(
                parameter_name=name, breakpoints_fingerprint=_fingerprint_breakpoints(envelope)
            )
        )
    return summaries


def _describe_parameter(target: ElementTree.Element, parents: ParentMap) -> str:
    parameter = parents[target]
    parameter_name = _read_parameter_name(parameter, parents)
    device = _find_enclosing_device(parameter, parents)
    return f"{read_device_name(device)}: {parameter_name}" if device is not None else parameter_name


def _read_parameter_name(parameter: ElementTree.Element, parents: ParentMap) -> str:
    if parameter.tag == "ParameterValue":
        # Plugin parameters: <PluginFloatParameter><ParameterName Value="Cutoff"/><ParameterValue>
        plugin_parameter_name = value_at(parents.get(parameter), "ParameterName")
        return plugin_parameter_name or "Parameter"
    if parameter.tag == "Send":
        return f"Send {_send_letter(parameter, parents)}"
    return _PARAMETER_NAME_BY_XML_TAG.get(parameter.tag) or split_camel_case(parameter.tag)


def _send_letter(send: ElementTree.Element, parents: ParentMap) -> str:
    """Sends are listed in return-track order: the first <TrackSendHolder> is Send A."""
    holder = parents.get(send)
    sends = parents.get(holder) if holder is not None else None
    if holder is None or sends is None:
        return "?"
    return chr(ord("A") + list(sends).index(holder))


def _find_enclosing_device(
    element: ElementTree.Element, parents: ParentMap
) -> ElementTree.Element | None:
    """The innermost device around `element`: the ancestor that is a child of <Devices>."""
    current = element
    while current in parents:
        parent = parents[current]
        if parent.tag == "Devices":
            return current
        current = parent
    return None


def _envelopes_with_automation(track_element: ElementTree.Element) -> list[ElementTree.Element]:
    return [
        envelope
        for envelope in track_element.findall("AutomationEnvelopes/Envelopes/AutomationEnvelope")
        if _has_breakpoints_in_song(envelope)
    ]


def _has_breakpoints_in_song(envelope: ElementTree.Element) -> bool:
    return any(event.get("Time") != _BEFORE_SONG_START_TIME for event in _events(envelope))


def _fingerprint_breakpoints(envelope: ElementTree.Element) -> str:
    return fingerprint(describe_without_ids(event) for event in _events(envelope))


def _events(envelope: ElementTree.Element) -> list[ElementTree.Element]:
    events = envelope.find("Automation/Events")
    return list(events) if events is not None else []
