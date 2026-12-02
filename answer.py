"""Step 3: the answer bot.

Search the textbooks -> give the best passages to Gemini -> answer with page citations.
If the textbooks don't contain the answer, say so.

Run:  python answer.py "What is Ohm's law?"
"""
import os
import sys
import time

from dotenv import load_dotenv

from hybrid_search import hybrid_search

load_dotenv()                                   # reads GEMINI_API_KEY from the .env file

# Which AI writes the answers: "groq" (free, fast) or "gemini".
PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
GROQ_MODELS = [m.strip() for m in os.getenv(
    "GROQ_MODELS", "llama-3.3-70b-versatile,llama-3.1-8b-instant").split(",") if m.strip()]
GEMINI_MODELS = [m.strip() for m in os.getenv(
    "GEMINI_MODELS", "gemini-2.5-flash,gemini-3.5-flash,gemini-2.5-flash-lite").split(",") if m.strip()]
TIMEOUT_SECONDS = 30    # never wait longer than this for one AI call
TOP_K = 5
MIN_SCORE = 0.60        # if even the best passage scores below this, say "not found"
NOT_FOUND_MSG = "I couldn't find this in the two textbooks, so I can't answer it reliably."

SYSTEM_RULES = """You are an electronics study assistant for diploma and B.E. students.
Answer ONLY using the numbered passages given to you. Do not use outside knowledge.
After each fact, add the passage number in square brackets, like [1] or [2].
Keep the answer short and clear. Write formulas in plain text, e.g. V = I x R.
If the passages do not contain the answer, reply with exactly: NOT_FOUND"""


def build_prompt(question: str, passages: list) -> str:
    blocks = []
    for n, p in enumerate(passages, start=1):
        blocks.append(f"[{n}] ({p['book']}, PDF page {p['page']})\n{p['text']}")
    return "PASSAGES:\n\n" + "\n\n".join(blocks) + f"\n\nQUESTION: {question}"


def _is_busy(error) -> bool:
    return any(code in str(error) for code in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "rate"))


def _ask_groq(prompt: str) -> str:
    from groq import Groq

    client = Groq(api_key=os.environ["GROQ_API_KEY"], timeout=TIMEOUT_SECONDS, max_retries=0)
    last_error = None
    for model in GROQ_MODELS:
        for attempt in range(3):
            try:
                resp = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "system", "content": SYSTEM_RULES},
                              {"role": "user", "content": prompt}],
                    temperature=0.2,
                )
                return (resp.choices[0].message.content or "").strip()
            except Exception as e:                      # noqa: BLE001
                last_error = e
                if _is_busy(e):
                    time.sleep(2 * (attempt + 1))
                    continue
                break
    raise RuntimeError(f"Groq call failed on all models. Last error: {last_error}")


def _ask_gemini(prompt: str) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(
        api_key=os.environ["GEMINI_API_KEY"],
        http_options=types.HttpOptions(timeout=TIMEOUT_SECONDS * 1000),   # milliseconds
    )
    config = types.GenerateContentConfig(system_instruction=SYSTEM_RULES, temperature=0.2)
    last_error = None
    for model in GEMINI_MODELS:
        for attempt in range(2):
            try:
                resp = client.models.generate_content(model=model, contents=prompt, config=config)
                return (resp.text or "").strip()
            except Exception as e:                      # noqa: BLE001
                last_error = e
                if _is_busy(e):
                    time.sleep(2 * (attempt + 1))
                    continue
                break
    raise RuntimeError(f"Gemini call failed on all models. Last error: {last_error}")


def ask_llm(prompt: str) -> str:
    """Send the prompt to the chosen AI provider and return its text."""
    return _ask_groq(prompt) if PROVIDER == "groq" else _ask_gemini(prompt)


def answer_question(question: str) -> dict:
    passages, top_vector_score = hybrid_search(question, k=TOP_K)
    if not passages or top_vector_score < MIN_SCORE:
        return {"answer": NOT_FOUND_MSG, "found": False, "sources": []}

    text = ask_llm(build_prompt(question, passages))
    if "NOT_FOUND" in text:
        return {"answer": NOT_FOUND_MSG, "found": False, "sources": []}

    sources = [
        {"n": n, "book": p["book"], "page": p["page"], "section": p["section"], "score": p["score"],
         "text": p["text"][:350]}
        for n, p in enumerate(passages, start=1)
    ]
    return {"answer": text, "found": True, "sources": sources}


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "What is Ohm's law?"
    result = answer_question(q)
    print("\nANSWER:\n" + result["answer"])
    if result["sources"]:
        print("\nSOURCES:")
        for s in result["sources"]:
            print(f"  [{s['n']}] {s['book']} - PDF page {s['page']} ({s['section']})")
