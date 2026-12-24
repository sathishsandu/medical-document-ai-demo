import pytest

from medextract import normalize as n


@pytest.mark.parametrize("a, b", [("BID", "twice daily"), ("q8h PRN", "every 8 hours as needed"),
                                  ("QD", "daily"), ("b.i.d.", "twice a day"), ("QHS", "nightly at bedtime"),
                                  ("twice daily with meals", "twice daily")])
def test_same_frequency(a, b):
    assert n.frequency_key(a) == n.frequency_key(b)


@pytest.mark.parametrize("a, b", [("BID", "TID"), ("every 4 hours", "every 8 hours"), ("daily", "daily as needed"),
                                  ("daily", None)])
def test_different_frequency(a, b):
    assert n.frequency_key(a) != n.frequency_key(b)


def test_dose():
    assert n.dose_key("25 mg") == n.dose_key("25mg tablet") == n.dose_key("25 milligrams")
    assert n.dose_key("75 mcg") != n.dose_key("75 mg")
    assert n.dose_key("2.5 mg") != n.dose_key("25 mg")
    assert n.dose_key(None) == ""


def test_dates():
    assert n.date_iso("4/13/26") == n.date_iso("April 13, 2026") == "2026-04-13"
    assert n.date_iso("March 2026") is None
    assert n.date_iso(None) is None


def test_medication_names():
    assert n.same_medication("Metoprolol", "metoprolol tartrate")
    assert not n.same_medication("Metoprolol tartrate", "Metoprolol succinate")
    assert not n.same_medication("", "Aspirin")


def test_prescribers():
    assert n.same_prescriber("Dr. Hannah Quill", "Hannah Quill, MD")
    assert n.same_prescriber("Dr. H. Quill", "Dr. Hannah Quill")
    assert not n.same_prescriber("Dr. Hannah Quill", "Dr. Samuel Voss")
    assert not n.same_prescriber("Dr. Hannah Quill", None)
