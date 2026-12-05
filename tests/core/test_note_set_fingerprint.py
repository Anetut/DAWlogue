from ableton_vcs.core.note_set_fingerprint import (
    combine_note_set_fingerprints,
    fingerprint_note_set,
)


def test_order_does_not_matter_but_repeats_do() -> None:
    assert fingerprint_note_set(["a", "b"]) == fingerprint_note_set(["b", "a"])
    assert fingerprint_note_set(["a", "a"]) != fingerprint_note_set(["a"])


def test_sets_combine_into_the_fingerprint_of_all_their_notes() -> None:
    parts = [fingerprint_note_set(["a", "b"]), fingerprint_note_set(["c"])]
    assert combine_note_set_fingerprints(parts) == fingerprint_note_set(["a", "b", "c"])


def test_an_empty_set_has_a_fingerprint_too() -> None:
    assert fingerprint_note_set([]) == "0" * 16
