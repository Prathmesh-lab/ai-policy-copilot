def filter_relevant_chunks(
    chunks: list[dict],
    min_score: float = -3.0,
) -> list[dict]:

    if not chunks:
        return []

    relevant_chunks = [chunk for chunk in chunks if chunk["rerank_score"] >= min_score]

    return relevant_chunks
