"""Write results as JSON and CSV."""

import csv
import json
from pathlib import Path

COLUMNS = ("case_id", "id", "medication", "dose", "frequency", "start_date", "prescriber", "page",
           "status", "flags", "evidence", "note")


def csv_safe(value):
    """Stop a spreadsheet from running document text as a formula."""
    if isinstance(value, str) and value[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + value
    return value


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_csv(path: Path, results: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # utf-8-sig so Excel reads accented names correctly
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, COLUMNS)
        writer.writeheader()
        for result in results:
            for record in result["records"]:
                row = {**record, "case_id": result["case_id"], "flags": "; ".join(record["flags"])}
                writer.writerow({name: csv_safe(row[name]) for name in COLUMNS})
