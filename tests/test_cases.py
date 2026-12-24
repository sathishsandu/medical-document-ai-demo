"""The synthetic PDFs and the answer key must agree with each other."""

import json
from pathlib import Path

import pytest

from medextract.pdf_pages import load_pages, quote_boxes, quote_on_page

CASES = Path(__file__).resolve().parent.parent / "cases"


def key(name):
    return json.loads((CASES / "answer_key" / f"{name}.json").read_text(encoding="utf-8"))["rows"]


@pytest.mark.parametrize("name, page_count", [("case_01", 3), ("case_02", 4)])
def test_every_answer_is_printed_on_its_page(name, page_count):
    pages = load_pages(CASES / f"{name}.pdf")
    assert len(pages) == page_count
    for row in key(name):
        assert quote_on_page(row["evidence"], pages[row["page"] - 1].text), row


def test_every_digital_page_is_marked_synthetic():
    for name in ("case_01", "case_02"):
        assert all("SYNTHETIC RECORD" in p.text for p in load_pages(CASES / f"{name}.pdf"))


def test_case_03_is_a_scan_with_no_text():
    pages = load_pages(CASES / "case_03.pdf")
    assert len(pages) == 3
    assert all(p.is_scan for p in pages)


def test_quote_is_located_on_the_page():
    boxes = quote_boxes(CASES / "case_01.pdf", 1, "Aspirin 81 mg once daily")
    assert len(boxes) == 1
    left, top, width, height = boxes[0]
    assert 0 < left < 0.3 and 0.4 < top < 0.7 and width > 0.1 and height < 0.05


def test_wrong_quote_is_not_located():
    assert quote_boxes(CASES / "case_01.pdf", 1, "Aspirin 325 mg") == []
