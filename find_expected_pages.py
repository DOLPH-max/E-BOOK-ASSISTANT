import json
from pathlib import Path

CHUNKS_FILE = Path("chunks.jsonl")

SEARCHES = {
    "Q2 Series resistance": ["resistors in series", "series resistance", "equivalent resistance"],
    "Q3 Parallel resistance": ["resistors in parallel", "parallel resistance"],
    "Q4 Kirchhoff voltage law": ["Kirchhoff's voltage law", "Kirchhoff voltage law", "KVL"],
    "Q5 Electrical power": ["electrical power", "power dissipated", "power equation"],
    "Q6 Voltage divider": ["voltage divider rule", "voltage divider"],
    "Q7 RC time constant": ["time constant", "RC circuits"],
    "Q8 Diode forward bias": ["forward-bias", "forward bias"],
    "Q9 Zener regulation": ["Zener regulation", "Zener diode"],
    "Q10 BJT operating regions": ["operating regions", "cutoff", "saturation", "active region"],
    "Q11 JFET drain current": ["Shockley equation", "drain current", "IDSS"],
    "Q12 JFET common-source gain": ["common-source", "voltage gain", "JFET"],
}

if not CHUNKS_FILE.exists():
    raise SystemExit("chunks.jsonl not found. Run this script from your E-BOOK-ASSISTANT folder.")

chunks = []
with CHUNKS_FILE.open(encoding="utf-8") as f:
    for line in f:
        try:
            chunks.append(json.loads(line))
        except json.JSONDecodeError:
            pass

for title, terms in SEARCHES.items():
    print("\n" + "=" * 70)
    print(title)
    matches = []
    for chunk in chunks:
        section = str(chunk.get("section", ""))
        content = str(chunk.get("text", ""))
        book = str(chunk.get("book", ""))
        haystack = (section + " " + content).lower()
        score = sum(1 for term in terms if term.lower() in haystack)
        if score:
            matches.append((score, chunk))
    matches.sort(key=lambda x: x[0], reverse=True)
    seen = set()
    count = 0
    for score, chunk in matches:
        key = (chunk.get("book"), chunk.get("page"), chunk.get("section"))
        if key in seen:
            continue
        seen.add(key)
        print(
            f"p.{chunk.get('page', '?')} | {chunk.get('book', '')} | "
            f"{chunk.get('section', '')}"
        )
        count += 1
        if count >= 8:
            break
    if count == 0:
        print("No matching chunks found.")
