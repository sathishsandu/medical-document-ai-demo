"""Build the data and page images for the static review page in docs/."""

import hashlib
import json
import shutil
from pathlib import Path

from .checks import build_records
from .pdf_pages import load_pages, quote_boxes
from .schema import ExtractedRow


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sample_records(case_id: str, key: dict, pages: list) -> list[dict]:
    """Answer-key rows in the shape of a result, so the page works before any AI run."""
    rows = [ExtractedRow(**row, legibility_note=None) for row in key["rows"]]
    return build_records(case_id, rows, pages)


def build_site(cases_dir: Path, output_dir: Path, docs_dir: Path) -> dict[str, str]:
    """Write docs/data.js and docs/pages/. Returns the data source used for each case.

    A saved AI result is used only if it was made from the current PDF. Otherwise the
    case shows answer-key rows, labelled as sample data.
    """
    images = docs_dir / "pages"
    shutil.rmtree(images, ignore_errors=True)
    images.mkdir(parents=True)

    cases = []
    for key_path in sorted((cases_dir / "answer_key").glob("*.json")):
        key = json.loads(key_path.read_text(encoding="utf-8"))
        case_id = key["case_id"]
        pdf = cases_dir / f"{case_id}.pdf"
        pages = load_pages(pdf)
        page_files = []
        for page in pages:
            name = f"{case_id}-p{page.number}.jpg"
            (images / name).write_bytes(page.jpeg)
            page_files.append(f"pages/{name}")

        result_path = output_dir / f"{case_id}.json"
        run = None
        if result_path.exists():
            saved = json.loads(result_path.read_text(encoding="utf-8"))
            if saved["source_sha256"] == file_hash(pdf):
                run = saved
        records = run["records"] if run else sample_records(case_id, key, pages)
        for record in records:
            in_file = 1 <= record["page"] <= len(pages)
            record["boxes"] = quote_boxes(pdf, record["page"], record["evidence"]) if in_file else []

        cases.append(
            {
                "case_id": case_id,
                "title": key["title"],
                "source": "ai_run" if run else "sample",
                "run": {k: run[k] for k in ("model", "run_at", "usage", "score")} if run else None,
                "pages": page_files,
                "records": records,
            }
        )
    payload = json.dumps(cases, ensure_ascii=False, indent=1).replace("<", "\\u003c")
    (docs_dir / "data.js").write_text(f"window.CASES = {payload};\n", encoding="utf-8")
    return {c["case_id"]: c["source"] for c in cases}
