from app.core.database import SessionLocal

from app.retrieval.vector_search import search_similar_chunks
from app.retrieval.keyword_search import search_keyword_chunks
from app.retrieval.hybrid_search import hybrid_search

query = "What are the rules for carrying forward unused annual leave?"

with SessionLocal() as db:

    # 1. Vector search
    vector_results = search_similar_chunks(
        db=db,
        query=query,
        top_k=20,
    )

    # 2. Keyword search
    keyword_results = search_keyword_chunks(
        db=db,
        query=query,
        top_k=20,
    )

    # 3. Hybrid search
    hybrid_results = hybrid_search(
        db=db,
        query=query,
        top_k=5,
        candidate_k=20,
    )

    # Display vector results
    print("\n========== VECTOR SEARCH ==========")

    for rank, result in enumerate(vector_results, start=1):
        print(
            f"\nRank: {rank}",
            f"\nFile: {result['filename']}",
            f"\nPage: {result['page_number']}",
            f"\nChunk ID: {result['chunk_id']}",
            f"\nContent: {result['content'][:200]}",
        )

    # Display keyword results
    print("\n========== KEYWORD SEARCH ==========")

    for rank, result in enumerate(keyword_results, start=1):
        print(
            f"\nRank: {rank}",
            f"\nFile: {result['filename']}",
            f"\nPage: {result['page_number']}",
            f"\nChunk ID: {result['chunk_id']}",
            f"\nContent: {result['content'][:200]}",
        )

    # Display hybrid results
    print("\n========== HYBRID SEARCH ==========")

    for rank, result in enumerate(hybrid_results, start=1):
        print(
            f"\nRank: {rank}",
            f"\nFile: {result['filename']}",
            f"\nPage: {result['page_number']}",
            f"\nChunk ID: {result['chunk_id']}",
            f"\nVector rank: {result['vector_rank']}",
            f"\nKeyword rank: {result['keyword_rank']}",
            f"\nRRF score: {result['rrf_score']:.6f}",
            f"\nContent: {result['content'][:200]}",
        )
