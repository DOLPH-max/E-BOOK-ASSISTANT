"""Step 2: meaning search (vector search).

Run once to build the index:   python vector_search.py build
Then try a question:           python vector_search.py "What is Ohm's law?"
"""
import json
import sys
from pathlib import Path

import faiss
import numpy as np

CHUNKS_FILE = Path("chunks.jsonl")
INDEX_FILE = Path("chunks.faiss")
MODEL_NAME = "BAAI/bge-small-en-v1.5"          # small, fast, free BGE embedding model
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

_model = None
_index = None
_chunks = None


def get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def load_chunks():
    global _chunks
    if _chunks is None:
        with CHUNKS_FILE.open(encoding="utf-8") as f:
            _chunks = [json.loads(line) for line in f]
    return _chunks


def build_index():
    """Turn every chunk into a list of numbers (embedding) and store them in FAISS."""
    chunks = load_chunks()
    texts = [c["text"] for c in chunks]
    print(f"Embedding {len(texts)} chunks... (first run also downloads the model)")
    vectors = get_model().encode(
        texts, batch_size=32, normalize_embeddings=True, show_progress_bar=True
    )
    vectors = np.asarray(vectors, dtype="float32")
    index = faiss.IndexFlatIP(vectors.shape[1])   # inner product = cosine on normalized vectors
    index.add(vectors)
    faiss.write_index(index, str(INDEX_FILE))
    print(f"Saved index to {INDEX_FILE}")


def vector_search(query: str, k: int = 5):
    """Return the k chunks closest in meaning to the question."""
    global _index
    if _index is None:
        _index = faiss.read_index(str(INDEX_FILE))
    q = get_model().encode([QUERY_PREFIX + query], normalize_embeddings=True)
    scores, ids = _index.search(np.asarray(q, dtype="float32"), k)
    chunks = load_chunks()
    results = []
    for score, i in zip(scores[0], ids[0]):
        if i == -1:
            continue
        r = dict(chunks[i])
        r["score"] = float(score)
        results.append(r)
    return results


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
    elif sys.argv[1] == "build":
        build_index()
    else:
        question = " ".join(sys.argv[1:])
        for r in vector_search(question, k=5):
            print(f"[{r['score']:.3f}] {r['book']} | p.{r['page']} | {r['section']}")
            print("   ", r["text"][:200], "...\n")
