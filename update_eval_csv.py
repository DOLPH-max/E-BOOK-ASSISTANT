import csv
from pathlib import Path

csv_path = Path("evaluation_results.csv")
if not csv_path.exists():
    raise SystemExit("evaluation_results.csv not found. Run this from your E-BOOK-ASSISTANT folder.")

# Expected supporting PDF pages verified from the textbook chunks:
expected_pages = {
    1: 79,
    2: 77,
    3: 112,
    4: 42,   # Semiconductor Devices, Example 2.1: explicitly applies KVL
    5: 81,   # DC Electrical Circuit Analysis, Example 3.4: power law P = I^2 R
    6: 82,
    7: 275,
    8: 31,
    9: 78,
    10: 90,
    11: 282,
    12: 306,
}

def pages_set(value):
    return {part.strip() for part in (value or "").split(",") if part.strip()}

with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    fields = reader.fieldnames

if not rows or not fields:
    raise SystemExit("CSV is empty or has an invalid header.")

for row in rows:
    qnum = int(row["question_number"])
    expected = expected_pages[qnum]
    row["expected_page"] = str(expected)
    row["vector_hit"] = str(str(expected) in pages_set(row["vector_top5_pages"]))
    row["hybrid_hit"] = str(str(expected) in pages_set(row["hybrid_top5_pages"]))

with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

total = len(rows)
vector_hits = sum(row["vector_hit"].lower() == "true" for row in rows)
hybrid_hits = sum(row["hybrid_hit"].lower() == "true" for row in rows)

print("\nEVALUATION SUMMARY (Top-5 hit rate)")
print("-" * 48)
print(f"Questions evaluated: {total}")
print(f"Vector-only:         {vector_hits}/{total} = {vector_hits / total:.1%}")
print(f"Hybrid + reranker:   {hybrid_hits}/{total} = {hybrid_hits / total:.1%}")
print("\nPer-question results:")
for row in rows:
    print(
        f"Q{row['question_number']:>2} | expected p.{row['expected_page']:<3} | "
        f"vector: {row['vector_hit']:<5} | hybrid: {row['hybrid_hit']:<5}"
    )
print(f"\nUpdated: {csv_path}")
print("Note: Q4 uses Semiconductor Devices p.42 (KVL application); "
      "Q5 uses DC Electrical Circuit Analysis p.81 (power-law example).")
