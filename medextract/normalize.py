"""Turn the many ways of writing a value into one comparable form.

Used to compare rows with each other and with the answer key. The values shown to
reviewers stay as written in the record.
"""

import re
from datetime import datetime

DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%m-%d-%Y", "%m-%d-%y", "%B %d, %Y", "%b %d, %Y", "%d %B %Y")

FREQUENCIES = {
    "once daily": {"qd", "od", "daily", "once daily", "once a day", "one time daily", "every day", "1x daily"},
    "twice daily": {"bid", "twice daily", "twice a day", "two times daily", "two times a day", "2x daily"},
    "three times daily": {"tid", "three times daily", "three times a day", "3x daily"},
    "four times daily": {"qid", "four times daily", "four times a day", "4x daily"},
    "at bedtime": {"qhs", "hs", "nightly", "at bedtime", "nightly at bedtime", "every night", "every night at bedtime"},
    "every morning": {"qam", "every morning", "each morning", "once daily in the morning", "daily in the morning"},
}
FREQUENCY_LOOKUP = {alias: name for name, aliases in FREQUENCIES.items() for alias in aliases}


def _clean(text: str | None) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip(" .,;:")


def date_iso(text: str | None) -> str | None:
    """ISO date for a US-style date, or None when there is no complete date to read."""
    value = (text or "").strip(" .,;")
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def date_key(text: str | None) -> str:
    return date_iso(text) or _clean(text)


def medication_key(text: str | None) -> str:
    return re.sub(r"[^a-z0-9 ]", "", _clean(text))


def same_medication(a: str, b: str) -> bool:
    """True for equal names, or when one adds words: 'metoprolol' and 'metoprolol tartrate'."""
    first, second = set(medication_key(a).split()), set(medication_key(b).split())
    return bool(first and second) and (first <= second or second <= first)


def dose_key(text: str | None) -> str:
    value = _clean(text).replace(",", "")
    value = re.sub(r"\bmilligrams?\b", "mg", value)
    value = re.sub(r"\b(micrograms?|ug|µg)\b", "mcg", value)
    value = re.sub(r"\bpuff\b", "puffs", value)
    if re.search(r"\d\s*(mg|mcg|g)\b", value):
        value = re.sub(r"\b(tablets?|tabs?|capsules?|caps?)\b", "", value)
    return re.sub(r"\s+", "", value)


def frequency_key(text: str | None) -> str:
    value = re.sub(r"[.,;()]", "", _clean(text))
    value, as_needed = re.subn(r"\b(as needed|prn)\b", "", value)
    value = re.sub(r"\bwith (meals|food)\b", "", value)
    value = re.sub(r"\bq\s*(\d+)\s*(h|hr|hrs|hours)\b", r"every \1 hours", value)
    value = re.sub(r"\s+", " ", value).strip()
    value = FREQUENCY_LOOKUP.get(value, value)
    return f"{value} as needed".strip() if as_needed else value


def prescriber_key(text: str | None) -> str:
    words = re.sub(r"[^a-z\- ]", " ", _clean(text)).split()
    return " ".join(w for w in words if w not in {"dr", "md", "do", "np", "pa", "pa-c", "doctor"})


def same_prescriber(a: str | None, b: str | None) -> bool:
    """Same last name, and first names that agree as far as both are written."""
    first, second = prescriber_key(a).split(), prescriber_key(b).split()
    if not first or not second:
        return first == second
    if first[-1] != second[-1]:
        return False
    if len(first) == 1 or len(second) == 1:
        return True
    x, y = first[0], second[0]
    return x == y or (min(len(x), len(y)) == 1 and x[0] == y[0])
