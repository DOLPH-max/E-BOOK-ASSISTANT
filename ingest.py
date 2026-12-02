"""Step 1: read the textbooks and save small chunks with page numbers.

Output: chunks.jsonl  (one JSON object per line)
Each chunk keeps: which book, which section, which PDF page, and the text.
"""
import json
import re
from pathlib import Path

import pymupdf  # PyMuPDF

BOOK_DIR = Path("BOOK")
OUT_FILE = Path("chunks.jsonl")

TITLES = {
    "Fiore_DC_Electrical_Circuit_Analysis.pdf": "DC Electrical Circuit Analysis (Fiore)",
    "Fiore_Semiconductor_Devices.pdf": "Semiconductor Devices (Fiore)",
}

CHUNK_WORDS = 180      # target size of one chunk
OVERLAP_WORDS = 30     # last words of a chunk repeat in the next one


def clean_page_text(text: str) -> str:
    """Remove repeated lines (this PDF doubles some headings) and blank noise."""
    lines = [ln.strip() for ln in text.splitlines()]
    out = []
    for ln in lines:
        if not ln:
            continue
        if out and ln == out[-1]:        # same line twice in a row
            continue
        out.append(ln)
    return re.sub(r"[ \t]+", " ", " ".join(out)).strip()


def section_map(doc) -> dict:
    """Map each PDF page number (1-based) to the latest section title from the book's outline."""
    page_title = {}
    for _level, title, page in doc.get_toc():
        if re.search(r"\.\s\.\s\.", title):   # skip table-of-contents lines with dots
            continue
        page_title[page] = title.strip()
    current = "Front matter"
    result = {}
    for p in range(1, len(doc) + 1):
        if p in page_title:
            current = page_title[p]
        result[p] = current
    return result


def split_words(text: str):
    words = text.split()
    step = CHUNK_WORDS - OVERLAP_WORDS
    for start in range(0, len(words), step):
        piece = words[start:start + CHUNK_WORDS]
        if len(piece) >= 25 or start == 0:       # skip tiny leftovers
            yield " ".join(piece)
        if start + CHUNK_WORDS >= len(words):
            break


def main():
    n = 0
    with OUT_FILE.open("w", encoding="utf-8") as out:
        for pdf_name, title in TITLES.items():
            path = BOOK_DIR / pdf_name
            if not path.exists():
                print(f"MISSING: {path}")
                continue
            doc = pymupdf.open(path)
            sections = section_map(doc)
            for page_no in range(1, len(doc) + 1):
                text = clean_page_text(doc[page_no - 1].get_text())
                if len(text) < 40:
                    continue
                for piece in split_words(text):
                    rec = {
                        "id": n,
                        "book": title,
                        "section": sections[page_no],
                        "page": page_no,          # PDF page number, as the brief asks
                        "text": piece,
                    }
                    out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    n += 1
            print(f"{title}: done ({len(doc)} pages)")
    print(f"Saved {n} chunks to {OUT_FILE}")


if __name__ == "__main__":
    main()
