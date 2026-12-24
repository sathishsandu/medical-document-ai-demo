"""Read PDF pages: render images, get the text layer, and locate quotes on the page."""

import io
from dataclasses import dataclass
from pathlib import Path

import pypdfium2 as pdfium

RENDER_LONG_EDGE = 1500  # pixels; enough to read small print


@dataclass
class Page:
    number: int  # 1-based position in the file
    text: str  # empty for a scan
    jpeg: bytes

    @property
    def is_scan(self) -> bool:
        return not self.text.strip()


def load_pages(path: Path) -> list[Page]:
    pages = []
    with pdfium.PdfDocument(path) as pdf:
        for index in range(len(pdf)):
            page = pdf[index]
            image = page.render(scale=RENDER_LONG_EDGE / max(page.get_size())).to_pil().convert("RGB")
            buffer = io.BytesIO()
            image.save(buffer, "JPEG", quality=85)
            text = page.get_textpage().get_text_bounded()
            pages.append(Page(index + 1, text, buffer.getvalue()))
    return pages


def squash(text: str) -> str:
    """Letters and digits only, so line breaks and table cells do not affect matching."""
    return "".join(c for c in text.lower() if c.isalnum())


def quote_on_page(quote: str, page_text: str) -> bool:
    needle = squash(quote)
    return bool(needle) and needle in squash(page_text)


def quote_boxes(path: Path, page_number: int, quote: str) -> list[list[float]]:
    """Boxes around a quote as [left, top, width, height], each a fraction of the page.

    Returns one box per line of text, or an empty list for scans and unmatched quotes.
    """
    needle = squash(quote)
    if not needle:
        return []
    with pdfium.PdfDocument(path) as pdf:
        page = pdf[page_number - 1]
        width, height = page.get_size()
        text_page = page.get_textpage()
        chars, positions = [], []
        for i in range(text_page.count_chars()):
            for c in squash(text_page.get_text_range(i, 1)):
                chars.append(c)
                positions.append(i)
        start = "".join(chars).find(needle)
        if start < 0:
            return []

        lines: list[list[float]] = []  # left, bottom, right, top in PDF points
        for i in positions[start : start + len(needle)]:
            left, bottom, right, top = text_page.get_charbox(i, loose=True)
            if lines and min(top, lines[-1][3]) - max(bottom, lines[-1][1]) > 0.5 * (top - bottom):
                last = lines[-1]
                lines[-1] = [min(last[0], left), min(last[1], bottom), max(last[2], right), max(last[3], top)]
            else:
                lines.append([left, bottom, right, top])
    return [
        [round(l / width, 4), round(1 - t / height, 4), round((r - l) / width, 4), round((t - b) / height, 4)]
        for l, b, r, t in lines
    ]
