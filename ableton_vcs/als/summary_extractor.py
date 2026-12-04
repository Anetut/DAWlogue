"""Turn a parsed Live Set XML tree into a ProjectSummary.

Each piece of the set is read by its own module in `als/parts/`; this module puts them together
and reads the song-wide settings (tempo, time signature) from the main track.

Ableton's XML differs between versions; every lookup is tolerant of missing elements so an
unusual set yields a partial summary instead of an error.
"""

import xml.etree.ElementTree as ElementTree

from ableton_vcs.als.parts.samples import find_external_sample_paths, find_sample_paths
from ableton_vcs.als.parts.tracks import summarize_tracks
from ableton_vcs.als.xml_values import value_at
from ableton_vcs.core.models.project_summary import ProjectSummary

# Live 12 renamed the master track to "Main".
_MAIN_TRACK_XML_TAGS = ("MainTrack", "MasterTrack")
# Live encodes the time signature as 99 * log2(denominator) + (numerator - 1); 201 means 4/4.
_TIME_SIGNATURE_DENOMINATOR_STEP = 99


def extract_project_summary(ableton_root: ElementTree.Element) -> ProjectSummary:
    """Read tempo, time signature, tracks with their devices, and referenced samples."""
    live_set = ableton_root.find("LiveSet")
    if live_set is None:
        live_set = ElementTree.Element("LiveSet")
    main_track = _find_main_track(live_set)
    return ProjectSummary(
        live_version=ableton_root.get("Creator"),
        tempo_bpm=_read_tempo(main_track),
        time_signature=_read_time_signature(main_track),
        tracks=tuple(summarize_tracks(live_set, main_track)),
        sample_paths=tuple(find_sample_paths(ableton_root)),
        external_sample_paths=tuple(find_external_sample_paths(ableton_root)),
    )


def _find_main_track(live_set: ElementTree.Element) -> ElementTree.Element | None:
    for tag in _MAIN_TRACK_XML_TAGS:
        main_track = live_set.find(tag)
        if main_track is not None:
            return main_track
    return None


def _read_tempo(main_track: ElementTree.Element | None) -> float | None:
    tempo_value = value_at(main_track, "DeviceChain/Mixer/Tempo/Manual")
    try:
        return float(tempo_value) if tempo_value is not None else None
    except ValueError:
        return None


def _read_time_signature(main_track: ElementTree.Element | None) -> str | None:
    encoded_value = value_at(main_track, "DeviceChain/Mixer/TimeSignature/Manual")
    if encoded_value is None or not encoded_value.isdigit():
        return None
    denominator_power, numerator_minus_one = divmod(
        int(encoded_value), _TIME_SIGNATURE_DENOMINATOR_STEP
    )
    return f"{numerator_minus_one + 1}/{2**denominator_power}"
