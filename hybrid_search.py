"""Hybrid retrieval: BGE vector search + BM25 + BGE cross-encoder reranking.

Run:
    python hybrid_search.py "What is Ohm's law?"

Returns:
    (best_chunks, best_vector_score)
The answer bot receives the best 5 reranked chunks. The vector score is retained
separately for the existing not-found threshold in answer.py.
"""

import re
import sys

from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

from vector_search import load_chunks, vector_search

STOPWORDS = set(
    """a an the is are was were be of in on at to for and or what which how why
    does do did with by from as that this it its can will should would about
    into than then""".split()
)

RERANKER_MODEL = "BAAI/bge-reranker-base"
CANDIDATE_COUNT = 15
RETRIEVAL_POOL = 30
FINAL_COUNT = 5

_bm25 = None
_chunks = None
_reranker = None


def _all_chunks():
    global _chunks
    if _chunks is None:
        _chunks = load_chunks()
    return _chunks


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [word for word in words if word not in STOPWORDS]


def _get_bm25():
    global _bm25
    if _bm25 is None:
        _bm25 = BM25Okapi([tokenize(chunk["text"]) for chunk in _all_chunks()])
    return _bm25


def bm25_search(query, k=RETRIEVAL_POOL):
    """Return the highest-scoring keyword matches."""
    scores = _get_bm25().get_scores(tokenize(query))
    order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
    chunks = _all_chunks()
    return [
        dict(chunks[i], score=float(scores[i]))
        for i in order
        if scores[i] > 0
    ]


def _get_reranker():
    global _reranker
    if _reranker is None:
        print(f"Loading reranker: {RERANKER_MODEL}")
        _reranker = CrossEncoder(RERANKER_MODEL)
    return _reranker


def hybrid_search(query, k=FINAL_COUNT, pool=CANDIDATE_COUNT):
    """Fuse vector + BM25 candidates, rerank top 15, and return best 5.

    Reciprocal Rank Fusion (RRF) combines the two retrieval rankings.
    A cross-encoder then scores each of the top `pool` candidates against
    the original question and sorts them by relevance.
    """
    vector_results = vector_search(query, k=RETRIEVAL_POOL)
    keyword_results = bm25_search(query, k=RETRIEVAL_POOL)

    best_vector_score = (
        float(vector_results[0]["score"]) if vector_results else 0.0
    )

    fused_scores = {}
    chunks_by_id = {}

    for results in (vector_results, keyword_results):
        for rank, result in enumerate(results, start=1):
            chunk_id = result["id"]
            fused_scores[chunk_id] = fused_scores.get(chunk_id, 0.0) + (
                1.0 / (60 + rank)
            )
            chunks_by_id.setdefault(chunk_id, result)

    candidate_ids = sorted(
        fused_scores,
        key=fused_scores.get,
        reverse=True,
    )[:pool]

    candidates = [chunks_by_id[chunk_id] for chunk_id in candidate_ids]

    if not candidates:
        return [], best_vector_score

    reranker = _get_reranker()
    pairs = [(query, candidate["text"]) for candidate in candidates]
    rerank_scores = reranker.predict(pairs)

    reranked = []
    for candidate, score in zip(candidates, rerank_scores):
        item = dict(candidate)
        item["retrieval_score"] = float(fused_scores[item["id"]])
        item["score"] = float(score)
        reranked.append(item)

    reranked.sort(key=lambda item: item["score"], reverse=True)
    return reranked[:k], best_vector_score


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "What is Ohm's law?"

    print("KEYWORD (BM25) top 5:")
    for result in bm25_search(question, 5):
        print(
            f"  p.{result['page']:<4} "
            f"{result['book'][:28]:<28} "
            f"{result['section'][:45]}"
        )

    print("\nHYBRID + RERANKED top 5:")
    results, vector_score = hybrid_search(question)
    print(f"Best vector score: {vector_score:.4f}")
    for result in results:
        print(
            f"  p.{result['page']:<4} "
            f"rerank={result['score']:.4f} "
            f"{result['book'][:28]:<28} "
            f"{result['section'][:45]}"
        )
