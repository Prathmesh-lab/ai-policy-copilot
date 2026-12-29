
from app.core.database import SessionLocal
from app.retrieval.hybrid_search import hybrid_search


def test_hybrid_search():
    db = SessionLocal()

    try:
        results = hybrid_search(
            db=db,
            query="How many days of earned leave can be carried forward?",
            top_k=5,
            candidate_k=20,
            source_filename="HR_Handbook.pdf",
        )

        print("\nHybrid Search Results:")

        for result in results:
            print("-----------------------------")
            print("Filename:", result["filename"])
            print("Page:", result["page_number"])
            print("Chunk Index:", result["chunk_index"])
            print("RRF Score:", result["rrf_score"])
            print("RRF Rank:", result["rrf_rank"])
            print("Rerank Score:", result["rerank_score"])
            print("Content:", result["content"][:200])

        assert len(results) > 0

        assert all(
            result["filename"] == "HR_Handbook.pdf"
            for result in results
        )

        assert all(
            "rrf_rank" in result and "rerank_score" in result
            for result in results
        )

        print("\nHYBRID SEARCH TEST PASSED")

    finally:
        db.close()


if __name__ == "__main__":
    test_hybrid_search()
