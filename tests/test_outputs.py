import csv
import json
import shutil
from pathlib import Path

from medextract.outputs import COLUMNS, write_csv
from medextract.site import build_site, file_hash

CASES = Path(__file__).resolve().parent.parent / "cases"


def test_csv_has_all_columns_and_blocks_formulas(tmp_path):
    record = dict.fromkeys(COLUMNS, None) | {"id": "c-01", "medication": "=1+1", "page": 1, "flags": ["a", "b"]}
    write_csv(tmp_path / "m.csv", [{"case_id": "c", "records": [record]}])
    with open(tmp_path / "m.csv", encoding="utf-8-sig", newline="") as handle:
        row = next(csv.DictReader(handle))
    assert tuple(row) == COLUMNS
    assert (row["case_id"], row["medication"], row["flags"], row["dose"]) == ("c", "'=1+1", "a; b", "")


def one_case(tmp_path):
    cases = tmp_path / "cases"
    (cases / "answer_key").mkdir(parents=True)
    shutil.copy(CASES / "case_01.pdf", cases)
    shutil.copy(CASES / "answer_key" / "case_01.json", cases / "answer_key")
    (tmp_path / "output").mkdir()
    (tmp_path / "docs").mkdir()
    return cases, tmp_path / "output", tmp_path / "docs"


def saved_result(sha):
    return json.dumps({"case_id": "case_01", "source_sha256": sha, "model": "m", "run_at": "2026-01-01",
                       "usage": {"cost_usd": 0.1}, "score": None, "records": []})


def test_page_says_sample_until_there_is_a_run(tmp_path):
    cases, output, docs = one_case(tmp_path)
    assert build_site(cases, output, docs) == {"case_01": "sample"}

    (output / "case_01.json").write_text(saved_result(file_hash(cases / "case_01.pdf")))
    assert build_site(cases, output, docs) == {"case_01": "ai_run"}


def test_result_from_an_older_pdf_is_not_shown(tmp_path):
    cases, output, docs = one_case(tmp_path)
    (output / "case_01.json").write_text(saved_result("different"))
    assert build_site(cases, output, docs) == {"case_01": "sample"}
