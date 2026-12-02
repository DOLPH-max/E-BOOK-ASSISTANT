import csv
from vector_search import vector_search
from hybrid_search import hybrid_search

# Add the correct supporting PDF page number for each question after checking
# the textbook. Question 1 is already labelled from the earlier project test.
QUESTIONS = [
    {"question": "What is Ohm's law?", "expected_page": 79},
    {"question": "How do you calculate the equivalent resistance of resistors in series?", "expected_page": ""},
    {"question": "How do you calculate the equivalent resistance of resistors in parallel?", "expected_page": ""},
    {"question": "What is Kirchhoff's voltage law?", "expected_page": ""},
    {"question": "How is electrical power calculated in a DC circuit?", "expected_page": ""},
    {"question": "How does a voltage divider circuit work?", "expected_page": ""},
    {"question": "What is the time constant of an RC circuit?", "expected_page": ""},
    {"question": "How does a semiconductor diode behave under forward bias?", "expected_page": ""},
    {"question": "How does a Zener diode regulate voltage?", "expected_page": ""},
    {"question": "What are the operating regions of a bipolar junction transistor?", "expected_page": ""},
    {"question": "How is the drain current of a JFET calculated?", "expected_page": ""},
    {"question": "How is the voltage gain of a JFET common-source amplifier calculated?", "expected_page": ""},
]

def pages(results):
    return [int(r["page"]) for r in results]

def show_results(label, results):
    print(f"  {label} top 5:")
    for rank, item in enumerate(results[:5], 1):
        print(
            f"    {rank}. p.{item.get('page', '?')} | "
            f"{item.get('book', '')} | {item.get('section', '')}"
        )

rows = []
vector_hits = hybrid_hits = labelled = 0

print("\nE-BOOK-ASSISTANT: VECTOR vs HYBRID + RERANKER EVALUATION")
print("=" * 68)

for number, item in enumerate(QUESTIONS, 1):
    question = item["question"]
    expected = item["expected_page"]
    print(f"\nQ{number}. {question}")
    v_results = vector_search(question, k=5)
    h_results, _ = hybrid_search(question, k=5)

    show_results("Vector-only", v_results)
    show_results("Hybrid + reranker", h_results)

    v_pages = pages(v_results)
    h_pages = pages(h_results)
    v_hit = h_hit = ""

    if expected != "":
        labelled += 1
        expected = int(expected)
        v_hit = expected in v_pages
        h_hit = expected in h_pages
        vector_hits += int(v_hit)
        hybrid_hits += int(h_hit)
        print(f"  Expected page {expected}: vector={'HIT' if v_hit else 'MISS'}, "
              f"hybrid={'HIT' if h_hit else 'MISS'}")
    else:
        print("  Expected page not labelled yet; add it in QUESTIONS to score this item.")

    rows.append({
        "question_number": number,
        "question": question,
        "expected_page": expected,
        "vector_top5_pages": ", ".join(map(str, v_pages)),
        "vector_hit": v_hit,
        "hybrid_top5_pages": ", ".join(map(str, h_pages)),
        "hybrid_hit": h_hit,
    })

with open("evaluation_results.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print("\n" + "=" * 68)
print(f"Saved detailed results to evaluation_results.csv")
print(f"Questions run: {len(QUESTIONS)}")
print(f"Questions with a verified expected page: {labelled}/{len(QUESTIONS)}")
if labelled:
    print(f"Vector-only Top-5 hit rate: {vector_hits}/{labelled} "
          f"({vector_hits / labelled * 100:.1f}%)")
    print(f"Hybrid + reranker Top-5 hit rate: {hybrid_hits}/{labelled} "
          f"({hybrid_hits / labelled * 100:.1f}%)")
if labelled < len(QUESTIONS):
    print("IMPORTANT: Do not report these partial percentages as the final 12-question result.")
    print("Fill in the remaining expected_page values in eval.py, then rerun it.")
