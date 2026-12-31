from functools import lru_cache


@lru_cache(maxsize=1)
def get_reranker():
    from sentence_transformers import CrossEncoder

    return CrossEncoder(RERANKER_MODEL)


# Model Configuration
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# Model is loaded lazily and cached after the first use.


def rerank_chunks(
    query: str,
    chunks: list[dict],
    top_k: int = 5,
) -> list[dict]:
    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if not chunks:
        return []

    # Create Query-document pairs
    pairs = [(query, chunk["content"]) for chunk in chunks]

    # Calculate relevence Score.
    scores = get_reranker().predict(pairs)

    # attach scores to corresponding chunks.
    ranked_chunks = []

    for chunk, score in zip(chunks, scores):
        ranked_chunks.append(
            {
                **chunk,
                "rerank_score": float(score),
            }
        )

    # sort by relevance score(highest first).
    ranked_chunks.sort(
        key=lambda chunk: chunk["rerank_score"],
        reverse=True,
    )
    return ranked_chunks[:top_k]
