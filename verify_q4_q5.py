import json
from pathlib import Path

path = Path("chunks.jsonl")
if not path.exists():
    raise SystemExit("chunks.jsonl not found. Run this from your E-BOOK-ASSISTANT folder.")

checks = {
    "Q4 KIRCHHOFF VOLTAGE LAW": [
        "kirchhoff's voltage law", "kirchhoff voltage law",
        "sum of the voltages", "sum of voltage", "voltage law",
        "closed loop", "around any closed"
    ],
    "Q5 ELECTRICAL POWER": [
        "p = vi", "p=vi", "power is the product",
        "electrical power", "power dissipated", "power equation",
        "rate at which electrical energy"
    ],
}

chunks = []
with path.open("r", encoding="utf-8") as f:
    for line in f:
        try:
            chunks.append(json.loads(line))
        except json.JSONDecodeError:
            continue

for heading, terms in checks.items():
    print("\n" + "=" * 70)
    print(heading)
    found = []
    for item in chunks:
        section = str(item.get("section", ""))
        content = str(item.get("text", ""))
        combined = (section + " " + content).lower()
        matches = [term for term in terms if term in combined]
        if matches:
            page = item.get("page", "?")
            book = item.get("book", "?")
            snippet = " ".join(content.split())[:420]
            found.append((len(matches), page, book, section, snippet, matches))
    found.sort(key=lambda x: (-x[0], str(x[1])))
    if not found:
        print("No matching chunk found.")
    for score, page, book, section, snippet, matches in found[:12]:
        print(f"\np.{page} | {book} | {section}")
        print(f"Matched: {', '.join(matches)}")
        print(snippet)
