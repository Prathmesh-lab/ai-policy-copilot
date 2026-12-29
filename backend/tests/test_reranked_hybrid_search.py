from app.core.database import SessionLocal
from app.retrieval.hybrid_search import hybrid_search

query = "What are the rules for carrying forward unused annual leave?"

db = SessionLocal()

try:
    results = hybrid_search(
        db=db,
        query=query,
        top_k=20,
        candidate_k=20,
    )

    for index, result in enumerate(results, start=1):
        print(f"\nRank: {index}")
        print("File:", result["filename"])
        print("Page:", result["page_number"])
        print("Vector Rank:", result["vector_rank"])
        print("Keyword Rank:", result["keyword_rank"])
        print("RRF Score:", result["rrf_score"])
        print("Rerank Score:", result["rerank_score"])
        print("Content:", result["content"][:300])
        print("Original RRF Rank:", result["rrf_rank"])
        print("Final Reranker Rank:", index)


finally:
    db.close()
