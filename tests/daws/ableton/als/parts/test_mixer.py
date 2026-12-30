import xml.etree.ElementTree as ElementTree

from redawnance.core.models.project_summary import MixerSummary
from redawnance.daws.ableton.als.parts.mixer import summarize_mixer
from tests.builders.als_files import make_parameter_xml, make_send_parameters_xml, make_track_xml

VOLUME_TARGET_ID = 100


def read_mixer(mixer_xml: str, automated_target_ids: frozenset[str] = frozenset()) -> MixerSummary:
    track_xml = make_track_xml("AudioTrack", 1, "Vox", mixer_xml=mixer_xml)
    return summarize_mixer(ElementTree.fromstring(track_xml), automated_target_ids)


def test_reads_volume_pan_and_sends() -> None:
    mixer_xml = (
        make_parameter_xml("Volume", VOLUME_TARGET_ID, 0.5)
        + make_parameter_xml("Pan", 101, -0.25)
        + make_send_parameters_xml(first_target_id=200, send_count=2, value=1)
    )
    assert read_mixer(mixer_xml) == MixerSummary(volume=0.5, pan=-0.25, sends=(1.0, 1.0))


def test_automated_setting_is_left_unknown() -> None:
    mixer_xml = make_parameter_xml("Volume", VOLUME_TARGET_ID, 0.5)
    mixer = read_mixer(mixer_xml, automated_target_ids=frozenset({str(VOLUME_TARGET_ID)}))
    assert mixer.volume is None


def test_missing_mixer_gives_empty_summary() -> None:
    track = ElementTree.fromstring('<AudioTrack Id="1" />')
    assert summarize_mixer(track) == MixerSummary()
