"""Create the three synthetic case files and their answer keys.

Every patient, prescriber and facility here is invented. The PDFs are already in
cases/, so you only need this script if you want to change them.

    python scripts/make_synthetic_cases.py

Case 03 is drawn with Windows handwriting and typewriter fonts. On other systems
the script falls back to a plain font, so the scan will look different.
"""

import json
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "cases"
KEYS = CASES / "answer_key"
BANNER = "SYNTHETIC RECORD - INVENTED PATIENT - FOR SOFTWARE DEMONSTRATION ONLY"


def row(medication, dose, frequency, start_date, prescriber, page, evidence, status="active"):
    """One answer-key row. start_date is ISO; None means the page does not say."""
    return {
        "medication": medication,
        "dose": dose,
        "frequency": frequency,
        "start_date": start_date,
        "prescriber": prescriber,
        "page": page,
        "status": status,
        "evidence": evidence,
    }


# --- Digital PDFs (cases 01 and 02) ---------------------------------------------

STYLES = getSampleStyleSheet()
HEAD = ["Medication", "Dose", "Frequency", "Start date", "Prescriber"]


def title(facility, heading, patient, date):
    return [
        Paragraph(facility, STYLES["Heading3"]),
        Paragraph(heading, STYLES["Title"]),
        Paragraph(f"<b>Patient:</b> {patient} &nbsp;&nbsp; <b>Document date:</b> {date}", STYLES["Normal"]),
        Spacer(1, 14),
    ]


def section(heading, *paragraphs):
    out = [Paragraph(heading, STYLES["Heading2"])]
    for text in paragraphs:
        out += [Paragraph(text, STYLES["BodyText"]), Spacer(1, 4)]
    return out


def table(rows, head=HEAD):
    t = Table([head, *rows], hAlign="LEFT", repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6ecf2")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#8a97a6")),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return [t, Spacer(1, 12)]


def build_digital(name, pages):
    def decorate(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(colors.HexColor("#a02020"))
        canvas.drawCentredString(letter[0] / 2, letter[1] - 28, BANNER)
        canvas.setFillColor(colors.HexColor("#555555"))
        canvas.setFont("Helvetica", 8)
        canvas.drawCentredString(letter[0] / 2, 28, f"Page {doc.page} of {len(pages)}")
        canvas.restoreState()

    story = []
    for i, flowables in enumerate(pages):
        if i:
            story.append(PageBreak())
        story += flowables
    SimpleDocTemplate(
        str(CASES / f"{name}.pdf"),
        pagesize=letter,
        title=f"{name} (synthetic)",
        author="Synthetic data generator",
        invariant=1,
    ).build(story, onFirstPage=decorate, onLaterPages=decorate)


def case_01():
    patient = "Robin Samplewood (fictional), age 58"
    pages = [
        title("Example Harbor Hospital (fictional)", "Discharge Summary", patient, "03/04/2026")
        + section(
            "Hospital course",
            "Admitted 03/02/2026 with chest discomfort. Cardiac enzymes were negative. Blood pressure and "
            "cholesterol were above target, and treatment was started before discharge.",
        )
        + section("Allergies", "Penicillin (rash).")
        + section("Family history", "Mother took warfarin for atrial fibrillation.")
        + section("Discharge medications")
        + table(
            [
                ["Lisinopril", "10 mg", "once daily", "03/04/2026", "Dr. Elena Marlowe"],
                ["Atorvastatin", "40 mg", "nightly at bedtime", "03/04/2026", "Dr. Elena Marlowe"],
                ["Aspirin", "81 mg", "once daily", "03/02/2026", "Dr. Owen Castellan"],
            ]
        ),
        title("Sample Creek Family Clinic (fictional)", "Follow-up Visit", patient, "03/25/2026")
        + section(
            "Assessment",
            "Fasting glucose remains high and HbA1c is 7.4 percent, consistent with type 2 diabetes. "
            "Insulin glargine was discussed but was not started.",
        )
        + section(
            "Plan",
            "Start metformin 500 mg twice daily with meals, beginning 03/25/2026. Recheck HbA1c in three months.",
            "Signed: Dr. Priya Holloway",
        ),
        title("Placeholder Pharmacy (fictional)", "Dispensing Record", patient, "03/26/2026")
        + table(
            [
                ["Metformin", "500 mg", "twice daily", "03/25/2026", "Dr. Priya Holloway"],
                ["Albuterol inhaler", "2 puffs", "every 4 hours as needed", "not recorded", "Dr. Priya Holloway"],
            ]
        ),
    ]
    marlowe, castellan, holloway = "Dr. Elena Marlowe", "Dr. Owen Castellan", "Dr. Priya Holloway"
    key = [
        row("Lisinopril", "10 mg", "once daily", "2026-03-04", marlowe, 1,
            "Lisinopril 10 mg once daily 03/04/2026 Dr. Elena Marlowe"),
        row("Atorvastatin", "40 mg", "nightly at bedtime", "2026-03-04", marlowe, 1,
            "Atorvastatin 40 mg nightly at bedtime 03/04/2026 Dr. Elena Marlowe"),
        row("Aspirin", "81 mg", "once daily", "2026-03-02", castellan, 1,
            "Aspirin 81 mg once daily 03/02/2026 Dr. Owen Castellan"),
        row("Metformin", "500 mg", "twice daily", "2026-03-25", holloway, 2,
            "Start metformin 500 mg twice daily with meals, beginning 03/25/2026"),
        row("Metformin", "500 mg", "twice daily", "2026-03-25", holloway, 3,
            "Metformin 500 mg twice daily 03/25/2026 Dr. Priya Holloway"),
        row("Albuterol inhaler", "2 puffs", "every 4 hours as needed", None, holloway, 3,
            "Albuterol inhaler 2 puffs every 4 hours as needed not recorded Dr. Priya Holloway"),
    ]
    build_digital("case_01", pages)
    return "Clean digital records", key


def case_02():
    patient = "Jordan Examplar (fictional), age 71"
    pages = [
        title("Mockingbird Heart Center (fictional)", "Cardiology Consultation", patient, "01/12/2026")
        + section("Reason for visit", "New atrial fibrillation with a resting heart rate of 112.")
        + section(
            "Plan",
            "Start metoprolol tartrate 25 mg twice daily on 01/12/2026.",
            "Start apixaban 5 mg twice daily on 01/12/2026.",
            "Diltiazem was considered and declined by the patient.",
            "Signed: Dr. Samuel Voss",
        ),
        title("Sample Creek Family Clinic (fictional)", "Primary Care Visit", patient, "02/09/2026")
        + section(
            "Current history",
            "Continues metoprolol tartrate 50 mg twice daily, started 01/12/2026 by Dr. Samuel Voss. "
            "Heart rate today is 74. Mild ankle swelling.",
        )
        + section(
            "Plan",
            "Start furosemide 20 mg every morning on 02/09/2026.",
            "Signed: Dr. Hannah Quill",
        ),
        title("Placeholder Pharmacy (fictional)", "Active Medication Profile", patient, "02/10/2026")
        + table(
            [
                ["Metoprolol tartrate", "25 mg", "BID", "01/12/2026", "Dr. Samuel Voss"],
                ["Apixaban", "5 mg", "BID", "01/12/2026", "Dr. Samuel Voss"],
                ["Furosemide", "20 mg", "every morning", "02/09/2026", "Dr. Hannah Quill"],
                ["Levothyroxine", "75 mcg", "once daily", "11/03/2025", "Dr. Hannah Quill"],
            ]
        ),
        title("Sample Creek Family Clinic (fictional)", "Behavioral Health Follow-up", patient, "02/17/2026")
        + section(
            "Medication history",
            "Sertraline 25 mg once daily was started 01/20/2026 by Dr. Hannah Quill and stopped on 02/16/2026.",
        )
        + section(
            "Plan",
            "Mood partly improved. Increase to sertraline 50 mg once daily, starting 02/17/2026.",
            "Signed: Dr. Hannah Quill",
        ),
    ]
    voss, quill = "Dr. Samuel Voss", "Dr. Hannah Quill"
    key = [
        row("Metoprolol tartrate", "25 mg", "twice daily", "2026-01-12", voss, 1,
            "Start metoprolol tartrate 25 mg twice daily on 01/12/2026"),
        row("Apixaban", "5 mg", "twice daily", "2026-01-12", voss, 1,
            "Start apixaban 5 mg twice daily on 01/12/2026"),
        row("Metoprolol tartrate", "50 mg", "twice daily", "2026-01-12", voss, 2,
            "Continues metoprolol tartrate 50 mg twice daily, started 01/12/2026 by Dr. Samuel Voss"),
        row("Furosemide", "20 mg", "every morning", "2026-02-09", quill, 2,
            "Start furosemide 20 mg every morning on 02/09/2026"),
        row("Metoprolol tartrate", "25 mg", "BID", "2026-01-12", voss, 3,
            "Metoprolol tartrate 25 mg BID 01/12/2026 Dr. Samuel Voss"),
        row("Apixaban", "5 mg", "BID", "2026-01-12", voss, 3,
            "Apixaban 5 mg BID 01/12/2026 Dr. Samuel Voss"),
        row("Furosemide", "20 mg", "every morning", "2026-02-09", quill, 3,
            "Furosemide 20 mg every morning 02/09/2026 Dr. Hannah Quill"),
        row("Levothyroxine", "75 mcg", "once daily", "2025-11-03", quill, 3,
            "Levothyroxine 75 mcg once daily 11/03/2025 Dr. Hannah Quill"),
        row("Sertraline", "25 mg", "once daily", "2026-01-20", quill, 4,
            "Sertraline 25 mg once daily was started 01/20/2026 by Dr. Hannah Quill", status="stopped"),
        row("Sertraline", "50 mg", "once daily", "2026-02-17", quill, 4,
            "Increase to sertraline 50 mg once daily, starting 02/17/2026"),
    ]
    build_digital("case_02", pages)
    return "Conflicting dose across records", key


# --- Scanned PDF (case 03) ------------------------------------------------------

W, H = 1275, 1650  # US Letter at 150 dpi


def font(names, size):
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def draw_page(lines, names, size, step, ink):
    img = Image.new("L", (W, H), 250)
    d = ImageDraw.Draw(img)
    d.text((W / 2, 60), BANNER, font=font(["arial.ttf", "DejaVuSans.ttf"], 20), fill=70, anchor="mm")
    y = 150
    for line in lines:
        d.text((110, y), line, font=font(names, size), fill=ink)
        y += step
    return img


def scan_effects(img, seed, angle, fade):
    """Skew, speckle, uneven toner, streaks and soft focus, repeatable from the seed."""
    rng = random.Random(seed)
    img = img.rotate(angle, resample=Image.Resampling.BICUBIC, fillcolor=236)
    shade = Image.linear_gradient("L").resize((W, H)).point(lambda v: 255 - int(v * fade))
    img = ImageChops.multiply(img, shade)
    noise = Image.frombytes("L", (W // 2, H // 2), rng.randbytes((W // 2) * (H // 2))).resize((W, H))
    img = Image.blend(img, noise, 0.13)
    d = ImageDraw.Draw(img)
    for _ in range(260):
        x, y, r = rng.randrange(W), rng.randrange(H), rng.choice([1, 1, 2, 3])
        d.ellipse((x, y, x + r, y + r), fill=rng.randrange(30, 120))
    for _ in range(3):
        x = rng.randrange(W)
        d.line((x, 0, x + rng.randrange(-6, 6), H), fill=150, width=1)
    return img.filter(ImageFilter.GaussianBlur(0.8))


def case_03():
    typed = ["cour.ttf", "DejaVuSansMono.ttf"]
    hand = ["segoepr.ttf", "Inkfree.ttf", "DejaVuSans.ttf"]

    p1 = draw_page(
        [
            "FAX  04/06/2026  14:22          PAGE 1 OF 3",
            "",
            "TESTFIELD PAIN CLINIC (FICTIONAL)",
            "REFERRAL LETTER",
            "",
            "Patient: Casey Mockford (fictional)  Age 46",
            "",
            "Thank you for seeing this patient with low",
            "back pain and numbness in the left leg.",
            "",
            "ALLERGIES: Codeine (nausea)",
            "",
            "MEDICATIONS STARTED 04/06/2026:",
            "  Gabapentin 300 mg three times daily",
            "  Ibuprofen 600 mg every 8 hours as needed",
            "",
            "Physical therapy twice weekly.",
            "",
            "Dr. Lucas Fernbrook",
        ],
        typed, 34, 62, 60,
    )
    p2 = draw_page(
        [
            "Demo Valley Urgent Care (fictional)",
            "",
            "Pt: Casey Mockford (fictional)",
            "Date: 4/13/26",
            "",
            "Rx",
            "1)  Amlodipine 5 mg QD",
            "      start 4/13/26",
            "",
            "2)  Prednisone 20 mg daily",
            "      start 4/13/26",
            "",
            "Return if BP over 160/100",
            "",
            "Dr. Nadia Abernale",
        ],
        hand, 42, 88, 50,
    )
    # An ink blot hides the prednisone dose, so the right answer is "not readable".
    d = ImageDraw.Draw(p2)
    x0 = 110 + d.textlength("2)  Prednisone ", font=font(hand, 42))
    x1 = x0 + d.textlength("20 mg", font=font(hand, 42))
    y0 = 150 + 9 * 88
    d.ellipse((x0 - 8, y0 - 6, x1 + 6, y0 + 80), fill=45)
    d.ellipse((x0 + 14, y0 + 40, x1 - 20, y0 + 104), fill=52)

    p3 = draw_page(
        [
            "DEMO VALLEY INFUSION CENTER (FICTIONAL)",
            "MEDICATION ADMINISTRATION RECORD",
            "",
            "Patient: Casey Mockford (fictional)",
            "",
            "--------------------------------------------",
            "GABAPENTIN       300 mg    TID",
            "  Start 04/06/2026   Dr. Lucas Fernbrook",
            "--------------------------------------------",
            "OMEPRAZOLE       20 mg     once daily",
            "  Start 04/07/2026   Dr. Lucas Fernbrook",
            "--------------------------------------------",
            "",
            "Given by: R. Placeholder, RN",
        ],
        typed, 34, 70, 95,
    )
    pages = [
        scan_effects(p1, 11, 1.6, 0.10),
        scan_effects(p2, 12, -2.2, 0.16),
        scan_effects(p3, 13, 2.8, 0.30),
    ]
    pages[0].save(
        CASES / "case_03.pdf", save_all=True, append_images=pages[1:], resolution=150, quality=62,
        title="case_03 (synthetic)", author="Synthetic data generator",
    )

    fernbrook, abernale = "Dr. Lucas Fernbrook", "Dr. Nadia Abernale"
    key = [
        row("Gabapentin", "300 mg", "three times daily", "2026-04-06", fernbrook, 1,
            "Gabapentin 300 mg three times daily"),
        row("Ibuprofen", "600 mg", "every 8 hours as needed", "2026-04-06", fernbrook, 1,
            "Ibuprofen 600 mg every 8 hours as needed"),
        row("Amlodipine", "5 mg", "QD", "2026-04-13", abernale, 2, "Amlodipine 5 mg QD start 4/13/26"),
        row("Prednisone", None, "daily", "2026-04-13", abernale, 2, "Prednisone [dose covered] daily start 4/13/26"),
        row("Gabapentin", "300 mg", "TID", "2026-04-06", fernbrook, 3,
            "GABAPENTIN 300 mg TID Start 04/06/2026 Dr. Lucas Fernbrook"),
        row("Omeprazole", "20 mg", "once daily", "2026-04-07", fernbrook, 3,
            "OMEPRAZOLE 20 mg once daily Start 04/07/2026 Dr. Lucas Fernbrook"),
    ]
    return "Messy scan with a hidden dose", key


def main():
    KEYS.mkdir(parents=True, exist_ok=True)
    for name, build in (("case_01", case_01), ("case_02", case_02), ("case_03", case_03)):
        label, key = build()
        data = {"case_id": name, "title": label, "synthetic": True, "rows": key}
        (KEYS / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print(f"{name}: {len(key)} answer-key rows")


if __name__ == "__main__":
    main()
