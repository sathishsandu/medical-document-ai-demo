from medextract.checks import build_records
from medextract.pdf_pages import Page
from medextract.schema import ExtractedRow

TEXT = "Metoprolol 25 mg BID 01/12/2026 Dr. Voss"


def make(**changes):
    row = {"medication": "Metoprolol", "dose": "25 mg", "frequency": "BID", "start_date": "01/12/2026",
           "prescriber": "Dr. Voss", "page": 1, "status": "active", "evidence": TEXT, "legibility_note": None}
    return ExtractedRow(**{**row, **changes})


def flags(*rows, texts=(TEXT, TEXT)):
    pages = [Page(i + 1, text, b"") for i, text in enumerate(texts)]
    return [r["flags"] for r in build_records("c", list(rows), pages)]


def test_clean_row_has_no_flags_and_an_iso_date():
    record = build_records("c", [make()], [Page(1, TEXT, b"")])[0]
    assert record["flags"] == []
    assert record["start_date"] == "2026-01-12"
    assert record["id"] == "c-01"


def test_same_start_date_and_different_dose_is_a_conflict():
    assert flags(make(), make(dose="50 mg", page=2)) == [["dose_conflict"], ["dose_conflict"]]


def test_missing_start_date_does_not_hide_a_conflict():
    first, second = flags(make(), make(dose="50 mg", page=2, start_date=None))
    assert "dose_conflict" in first and "dose_conflict" in second


def test_later_start_date_is_a_change_not_a_conflict():
    assert flags(make(), make(dose="50 mg", page=2, start_date="02/17/2026")) == [["dose_changed"], ["dose_changed"]]


def test_same_frequency_written_two_ways_is_not_a_conflict():
    assert flags(make(), make(frequency="twice daily", page=2)) == [[], []]


def test_missing_and_unreadable_values_are_flagged():
    assert flags(make(dose=None, legibility_note="Dose is covered")) == [["missing_dose", "hard_to_read"]]


def test_quote_that_is_not_on_the_page_is_flagged():
    assert flags(make(evidence="Metoprolol 100 mg daily")) == [["quote_not_found"]]


def test_scan_and_bad_page_number_are_flagged():
    assert flags(make(), texts=("",)) == [["scanned_page"]]
    assert flags(make(page=9)) == [["page_not_in_file"]]


def test_exact_repeat_on_a_page_is_dropped():
    assert len(flags(make(), make())) == 1
