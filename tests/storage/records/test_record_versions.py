import pytest

from redawnance.errors import HistoryFromNewerAppError, HistoryStoreError
from redawnance.storage.records.record_versions import JsonObject, upgrade_to_current


def _rename_title_to_label(data: JsonObject) -> JsonObject:
    return {key: value for key, value in data.items() if key != "title"} | {"label": data["title"]}


def _add_note(data: JsonObject) -> JsonObject:
    return {**data, "note": ""}


UPGRADES = {1: _rename_title_to_label, 2: _add_note}


def test_a_current_record_is_returned_unchanged() -> None:
    record = {"schema_version": 3, "label": "v1.0", "note": ""}
    assert upgrade_to_current(record, UPGRADES, current_version=3) == record


def test_an_old_record_goes_through_every_upgrade_step() -> None:
    upgraded = upgrade_to_current({"schema_version": 1, "title": "v1.0"}, UPGRADES, 3)
    assert upgraded == {"schema_version": 3, "label": "v1.0", "note": ""}


def test_a_record_without_a_version_is_the_first_format() -> None:
    upgraded = upgrade_to_current({"title": "v1.0"}, UPGRADES, current_version=2)
    assert upgraded == {"schema_version": 2, "label": "v1.0"}


def test_a_record_from_a_newer_app_is_refused() -> None:
    with pytest.raises(HistoryFromNewerAppError, match="saved by a newer"):
        upgrade_to_current({"schema_version": 4}, UPGRADES, current_version=3)


@pytest.mark.parametrize("version", ["2", 0, True, None])
def test_a_nonsense_version_is_a_damaged_record(version: object) -> None:
    with pytest.raises(HistoryStoreError):
        upgrade_to_current({"schema_version": version}, UPGRADES, current_version=3)
