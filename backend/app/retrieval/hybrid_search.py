from sqlalchemy.orm import Session

from app.retrieval.keyword_search import search_keyword_chunks
from app.retrieval.vector_search import search_similar_chunks
from app.retrieval.reranker import rerank_chunks


def reciprocal_rank_fusion(
    vector_results: list[dict],
    keyword_results: list[dict],
    top_k: int = 5,
    rrf_k: int = 60,
) -> list[dict]:
    """Combine vector and keyword search rankings using RRF."""

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if rrf_k < 0:
        raise ValueError("rrf_k cannot be negative.")

    combined_results = {}

    # Step 1: Process vector search results.
    for rank, result in enumerate(vector_results, start=1):
        chunk_id = result["chunk_id"]

        if chunk_id not in combined_results:
            combined_results[chunk_id] = {
                **result,
                "rrf_score": 0.0,
                "vector_rank": None,
                "keyword_rank": None,
            }

        combined_results[chunk_id]["rrf_score"] += 1 / (rrf_k + rank)
        combined_results[chunk_id]["vector_rank"] = rank

    # Step 2: Process keyword search results.
    for rank, result in enumerate(keyword_results, start=1):
        chunk_id = result["chunk_id"]

        if chunk_id not in combined_results:
            combined_results[chunk_id] = {
                **result,
                "rrf_score": 0.0,
                "vector_rank": None,
                "keyword_rank": None,
            }

        combined_results[chunk_id]["rrf_score"] += 1 / (rrf_k + rank)
        combined_results[chunk_id]["keyword_rank"] = rank

    # Step 3: Sort by RRF score, highest first.
    ranked_results = sorted(
        combined_results.values(),
        key=lambda result: result["rrf_score"],
        reverse=True,
    )

    return ranked_results[:top_k]


def hybrid_search(
    db: Session,
    query: str,
    top_k: int = 5,
    candidate_k: int = 20,
    source_filename: str | None = None,
) -> list[dict]:

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if candidate_k <= 0:
        raise ValueError("candidate_k must be greater than zero.")

    if top_k > candidate_k:
        raise ValueError("top_k cannot be greater than candidate_k.")

    # Step 1: Retrieve candidates using vector search.
    vector_results = search_similar_chunks(
        db=db,
        query=query,
        top_k=candidate_k,
        source_filename=source_filename,
    )

    # Step 2: Retrieve candidates using keyword search.
    keyword_results = search_keyword_chunks(
        db=db,
        query=query,
        top_k=candidate_k,
        source_filename=source_filename,
    )

    # Step 3: Combine both result lists using RRF.
    fused_results = reciprocal_rank_fusion(
        vector_results=vector_results,
        keyword_results=keyword_results,
        top_k=candidate_k,
    )

    # Step 4: Preserve original RRF ranking before reranking.
    for rrf_rank, chunk in enumerate(fused_results, start=1):
        chunk["rrf_rank"] = rrf_rank

    # Step 5: Rerank the fused candidates.
    final_results = rerank_chunks(
        query=query,
        chunks=fused_results,
        top_k=top_k,
    )

    return final_results
