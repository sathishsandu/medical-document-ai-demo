"""Rules that decide what a person should look at. Plain code, no AI."""

from itertools import combinations

from .normalize import date_iso, date_key, dose_key, frequency_key, same_medication
from .pdf_pages import Page, quote_on_page
from .schema import ExtractedRow

REQUIRED = ("dose", "frequency", "start_date", "prescriber")


def build_records(case_id: str, rows: list[ExtractedRow], pages: list[Page]) -> list[dict]:
    """Turn model rows into output records, each with the reasons it needs a closer look."""
    by_number = {p.number: p for p in pages}
    records = []
    seen = set()
    for row in sorted(rows, key=lambda r: r.page):
        identity = (row.medication.lower(), dose_key(row.dose), frequency_key(row.frequency),
                    date_key(row.start_date), row.page)
        if identity in seen:
            continue
        seen.add(identity)

        page = by_number.get(row.page)
        flags = [f"missing_{name}" for name in REQUIRED if not getattr(row, name)]
        if row.start_date and not date_iso(row.start_date):
            flags.append("unclear_start_date")
        if row.legibility_note:
            flags.append("hard_to_read")
        if page is None:
            flags.append("page_not_in_file")
        elif page.is_scan:
            flags.append("scanned_page")
        elif not quote_on_page(row.evidence, page.text):
            flags.append("quote_not_found")

        records.append(
            {
                "id": f"{case_id}-{len(records) + 1:02d}",
                "medication": row.medication,
                "dose": row.dose,
                "frequency": row.frequency,
                "start_date": date_iso(row.start_date) or row.start_date,
                "prescriber": row.prescriber,
                "page": row.page,
                "status": row.status,
                "evidence": row.evidence,
                "note": row.legibility_note,
                "flags": flags,
            }
        )
    flag_disagreements(records)
    return records


def flag_disagreements(records: list[dict]) -> None:
    """Compare entries for the same medication.

    Different start dates mean a recorded change. Otherwise two sources disagree about
    the same prescription, and a person has to settle it.
    """
    for a, b in combinations(records, 2):
        if not same_medication(a["medication"], b["medication"]):
            continue
        dates = {date_key(a["start_date"]), date_key(b["start_date"])}
        changed_over_time = len(dates) == 2 and "" not in dates
        for name, key in (("dose", dose_key), ("frequency", frequency_key)):
            values = {key(a[name]), key(b[name])}
            if len(values) == 2 and "" not in values:
                flag = f"{name}_changed" if changed_over_time else f"{name}_conflict"
                for record in (a, b):
                    if flag not in record["flags"]:
                        record["flags"].append(flag)
