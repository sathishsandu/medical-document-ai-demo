"""Score a run against the answer key."""

from .normalize import date_key, dose_key, frequency_key, same_medication, same_prescriber

FIELDS = ("medication", "dose", "frequency", "start_date", "prescriber", "page")


def field_matches(name: str, truth: dict, found: dict) -> bool:
    a, b = truth[name], found[name]
    if name == "medication":
        return same_medication(a, b)
    if name == "dose":
        return dose_key(a) == dose_key(b)
    if name == "frequency":
        return frequency_key(a) == frequency_key(b)
    if name == "start_date":
        return date_key(a) == date_key(b)
    if name == "prescriber":
        return same_prescriber(a, b)
    return a == b


def score(truth_rows: list[dict], records: list[dict]) -> dict:
    """Pair each answer-key row with its closest extracted row, then count correct fields.

    Rows pair only when the medication matches, and same-page pairs are made first. A
    missed row counts as wrong in all six fields. Extra rows are reported separately.
    A field that is blank in the key is correct only if the extraction left it blank.
    """
    candidates = []
    for t, truth in enumerate(truth_rows):
        for r, record in enumerate(records):
            if field_matches("medication", truth, record):
                agreement = sum(field_matches(f, truth, record) for f in FIELDS)
                candidates.append((truth["page"] != record["page"], -agreement, t, r))
    pairs: dict[int, int] = {}
    for _, _, t, r in sorted(candidates):
        if t not in pairs and r not in pairs.values():
            pairs[t] = r

    correct = dict.fromkeys(FIELDS, 0)
    mistakes = []
    for t, truth in enumerate(truth_rows):
        if t not in pairs:
            mistakes.append({"type": "missed_row", "medication": truth["medication"], "page": truth["page"]})
            continue
        record = records[pairs[t]]
        for name in FIELDS:
            if field_matches(name, truth, record):
                correct[name] += 1
            else:
                mistakes.append(
                    {"type": "wrong_field", "id": record["id"], "field": name,
                     "expected": truth[name], "found": record[name]}
                )
    for r, record in enumerate(records):
        if r not in pairs.values():
            mistakes.append({"type": "extra_row", "id": record["id"], "medication": record["medication"],
                             "page": record["page"]})
    return {
        "expected_rows": len(truth_rows),
        "found_rows": len(pairs),
        "extra_rows": len(records) - len(pairs),
        "correct_fields": sum(correct.values()),
        "total_fields": len(truth_rows) * len(FIELDS),
        "correct_by_field": correct,
        "mistakes": mistakes,
    }
