# Medication extraction from medical PDFs

A small program that reads medical case files and pulls out each medication with its dose, frequency, start date, prescriber and page number. It uses Claude to read the pages, plain code to check the results, and a review page where a person approves or corrects each entry.

**[Open the live demo](https://sathishsandu.github.io/medical-document-ai-demo/)**. It shows saved results and does not process files.

**Every patient, prescriber and facility in this repository is invented.** Do not run real patient records through it until the points under [Before using real records](#before-using-real-records) are settled.

## The three cases

| File | Pages | What it tests |
| --- | --- | --- |
| `cases/case_01.pdf` | 3 | Clean records. Includes an allergy, a relative's medication and a drug that was only discussed, none of which should be extracted. |
| `cases/case_02.pdf` | 4 | One page gives a different metoprolol dose from the other two. A separate sertraline increase is a real change, not a conflict. |
| `cases/case_03.pdf` | 3 | A skewed, speckled scan with no text layer. Page 2 uses a handwriting font, and an ink blot hides one dose. |

The expected answers are in `cases/answer_key/`.

## Results of the saved run

One run on 2026-12-24 with Claude Opus 5.6 at medium effort. The full output is in `output/`.

| Case | Entries found | Fields correct | Extra entries | AI cost |
| --- | --- | --- | --- | --- |
| 1. Clean digital records | 6 of 6 | 36 of 36 | 0 | $0.0519 |
| 2. Conflicting dose | 10 of 10 | 60 of 60 | 0 | $0.0709 |
| 3. Messy scan | 6 of 6 | 36 of 36 | 0 | $0.0483 |
| **Total** | **22 of 22** | **132 of 132** | **0** | **$0.1711** |

The dose conflict was flagged, and the dose under the ink blot was left blank instead of guessed. These are three short cases written for this demo, so a perfect score here is not an accuracy estimate for real records.

## Set up

You need Python 3.11 or later and a Claude API key from the [Claude Console](https://platform.claude.com/). API use is billed separately from a claude.ai plan.

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

macOS or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Put your key after `ANTHROPIC_API_KEY=` in `.env`. Git ignores that file.

## Run

On macOS or Linux, use `.venv/bin/python` in place of `.venv\Scripts\python`.

```powershell
.venv\Scripts\python -m medextract run
```

This sends the three cases to Claude, which costs money. For each case it prints the cost and the score. It writes:

- `output/medications.csv`: one row per medication entry, across all cases
- `output/case_XX.json`: the same rows, plus the model, tokens, cost and score
- `docs/`: the review page, updated with the new results

Then open `docs/index.html` in a browser. If a case has no saved run for the current PDF, the page shows rows from the answer key and labels them as sample data.

Other commands:

```powershell
.venv\Scripts\python -m medextract run path\to\file.pdf
.venv\Scripts\python -m medextract run --model claude-sonnet-5-6
.venv\Scripts\python -m medextract site
```

The first processes one file of your own, which appears in the output files but not on the review page. The second uses a cheaper model. The third rebuilds the review page without calling Claude.

## Test

```powershell
.venv\Scripts\python -m pytest
```

The tests use a stand-in for Claude, so they need no key and cost nothing. They check the code around the model. The score from a real run is what measures the model.

## How it works

1. **Read the pages.** Each page becomes an image with a `PAGE n` label. Digital pages also send their text. Scans go through the same path, so there is no separate OCR step.
2. **Extract.** One Claude request per case returns rows in a fixed structure that the API enforces. The instructions tell Claude to leave a field blank instead of guessing. An unusable reply is tried once more, and the tokens from both tries are counted in the cost.
3. **Check, in plain code.**
   - Each row must quote its source. On digital pages, the program confirms that the quote is on the page Claude named.
   - Entries for the same medication are compared. A different dose with the same or a missing start date is a **conflict**. A different dose with a different start date is a **change**.
   - Missing values, hard-to-read entries and scanned pages are flagged for the reviewer.
4. **Review.** The page shows each entry beside its source page, with the quoted text highlighted when the file has a text layer. Decisions stay in the reviewer's browser and can be downloaded as CSV or JSON.

A medication gets one row for each page it appears on. That keeps every page number traceable and makes conflicts visible.

## How the score works

Each row in the answer key has six fields: medication, dose, frequency, start date, prescriber and page. The score is the number of correct fields out of the total. A missed row counts as six wrong fields. Extra rows are reported separately. A field that is blank in the key is correct only if the program left it blank. Different spellings of the same value, such as "BID" and "twice daily", count as equal.

## How the cost works

Cost is the token count that the API reports, multiplied by the list prices in `medextract/pricing.py`. The file gives the date the prices were checked. The default model is Claude Opus 5.6.

## Limits

- Three short invented cases show that the approach works. They do not predict accuracy on real records, which need a larger, representative test set.
- The program cannot confirm quotes on scanned pages, so those rows are always flagged for a check by eye.
- Dates are read in US order, month first.
- The conflict check compares medication names as written. It does not know that a brand name and a generic name are the same drug.
- A whole case goes in one request. Very long files would need to be split.
- The review page has no login and stores nothing on a server. A production version would need user accounts and an audit log.

## Before using real records

Real patient records need the right agreements first. That includes a business associate agreement where HIPAA applies, and an API organization set up for it. Claude Opus 5.6 requires 30-day data retention for most organizations. See Anthropic's [API and data retention](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention) page.

## Files

| Path | Purpose |
| --- | --- |
| `medextract/extractor.py` | The instructions and the Claude request |
| `medextract/schema.py` | The structure Claude must return |
| `medextract/pdf_pages.py` | Page images, page text and finding quotes |
| `medextract/checks.py` | Flags and conflict rules |
| `medextract/normalize.py` | Comparing values written in different ways |
| `medextract/scoring.py`, `pricing.py` | Accuracy and cost |
| `medextract/site.py`, `docs/` | The review page |
| `scripts/make_synthetic_cases.py` | Creates the PDFs and the answer key |
