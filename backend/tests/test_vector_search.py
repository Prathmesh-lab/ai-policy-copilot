
from app.core.database import SessionLocal
from app.retrieval.vector_search import search_similar_chunks


def test_vector_search():
    db = SessionLocal()

    try:
        results = search_similar_chunks(
            db=db,
            query="How many days of earned leave can be carried forward?",
            top_k=5,
            source_filename="HR_Handbook.pdf",
        )

        print("\nVector Search Results:")

        for result in results:
            print("-----------------------------")
            print("Filename:", result["filename"])
            print("Page:", result["page_number"])
            print("Chunk Index:", result["chunk_index"])
            print("Distance:", result["distance"])
            print("Content:", result["content"][:200])

        assert len(results) > 0

        assert all(
            result["filename"] == "HR_Handbook.pdf"
            for result in results
        )

        print("\nTEST PASSED")

    finally:
        db.close()


if __name__ == "__main__":
    test_vector_search()
