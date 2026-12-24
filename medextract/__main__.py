"""Command line: python -m medextract run | site"""

import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from .checks import build_records
from .extractor import DEFAULT_MODEL, ExtractionError, extract
from .outputs import write_csv, write_json
from .pdf_pages import Page, load_pages
from .pricing import PRICES_CHECKED, cost_usd
from .scoring import score
from .site import build_site, file_hash

ROOT = Path(__file__).resolve().parent.parent
CASES, OUTPUT, DOCS = ROOT / "cases", ROOT / "output", ROOT / "docs"


def process(client: anthropic.Anthropic, pdf: Path, pages: list[Page], model: str) -> dict:
    result = extract(client, pages, model)
    records = build_records(pdf.stem, result.rows, pages)
    key_path = pdf.parent / "answer_key" / f"{pdf.stem}.json"
    key = json.loads(key_path.read_text(encoding="utf-8")) if key_path.exists() else None
    return {
        "case_id": pdf.stem,
        "source_file": pdf.name,
        "source_sha256": file_hash(pdf),
        "model": result.model,
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "usage": {
            "input_tokens": result.input_tokens,
            "output_tokens": result.output_tokens,
            "attempts": result.attempts,
            "cost_usd": cost_usd(model, result.input_tokens, result.output_tokens),
            "prices_checked": PRICES_CHECKED,
        },
        "score": score(key["rows"], records) if key else None,
        "records": records,
    }


def summary_line(result: dict) -> str:
    cost, marks = result["usage"]["cost_usd"], result["score"]
    parts = [
        f"{result['case_id']}: {len(result['records'])} rows",
        f"cost ${cost:.4f}" if cost is not None else "cost unknown (add this model to pricing.py)",
    ]
    if marks:
        share = marks["correct_fields"] / marks["total_fields"]
        parts.append(f"fields correct {marks['correct_fields']}/{marks['total_fields']} ({share:.0%})")
        parts.append(f"rows found {marks['found_rows']}/{marks['expected_rows']}, extra {marks['extra_rows']}")
    return " | ".join(parts)


def run(pdfs: list[Path], model: str) -> int:
    missing = [str(p) for p in pdfs if not p.is_file()]
    if missing or not pdfs:
        print("File not found: " + ", ".join(missing) if missing else "No PDFs to process.", file=sys.stderr)
        return 1

    load_dotenv(ROOT / ".env")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        os.environ.pop("ANTHROPIC_API_KEY", None)  # a blank line in .env would hide other sign-ins

    results, failures = [], 0
    try:
        client = anthropic.Anthropic()
        # PDFium is not thread-safe, so read every PDF here and only call Claude in parallel.
        loaded = [(pdf, load_pages(pdf)) for pdf in pdfs]
        with ThreadPoolExecutor(max_workers=3) as pool:
            jobs = [(pdf, pool.submit(process, client, pdf, pages, model)) for pdf, pages in loaded]
            for pdf, job in jobs:
                try:
                    result = job.result()
                except (ExtractionError, anthropic.APIStatusError, anthropic.APIConnectionError) as error:
                    if isinstance(error, anthropic.AuthenticationError):
                        raise
                    failures += 1
                    print(f"{pdf.stem}: FAILED - {error}", file=sys.stderr)
                    continue
                write_json(OUTPUT / f"{pdf.stem}.json", result)
                results.append(result)
                print(summary_line(result))
    except (anthropic.AuthenticationError, anthropic.AnthropicError, TypeError) as error:
        if isinstance(error, TypeError) and "authentication" not in str(error).lower():
            raise
        print("Could not sign in to the Claude API. Check ANTHROPIC_API_KEY in your .env file.", file=sys.stderr)
        return 1

    if results:
        # Include earlier results, so running one file does not drop the others from the CSV.
        saved = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(OUTPUT.glob("*.json"))]
        write_csv(OUTPUT / "medications.csv", saved)
        print(f"Saved to {OUTPUT}")
        rebuild_site()
    return 1 if failures else 0


def rebuild_site() -> None:
    for case_id, source in build_site(CASES, OUTPUT, DOCS).items():
        print(f"Review page: {case_id} shows {'the AI run' if source == 'ai_run' else 'SAMPLE data'}")


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m medextract", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run_parser = commands.add_parser("run", help="extract medications from PDFs with Claude (costs money)")
    run_parser.add_argument("pdfs", nargs="*", type=Path, help="PDF files; default is every file in cases/")
    run_parser.add_argument("--model", default=DEFAULT_MODEL)
    commands.add_parser("site", help="rebuild the review page from saved results")
    args = parser.parse_args()
    if args.command == "site":
        rebuild_site()
        return 0
    return run(args.pdfs or sorted(CASES.glob("*.pdf")), args.model)


if __name__ == "__main__":
    sys.exit(main())
