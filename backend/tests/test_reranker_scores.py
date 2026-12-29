from app.core.database import SessionLocal
from app.retrieval.hybrid_search import hybrid_search

QUESTIONS = [
    # Answerable questions
    "How many days of earned leave can be carried forward?",
    "How many casual leave days can an employee take in a calendar year?",
    "How many restricted holidays can an employee choose?",
    # Related topic, but requested detail is not established
    "How many paid holidays are provided specifically for employees' birthdays?",
    # Unrelated / unsupported question
    "Does the company offer pet insurance?",
]

SOURCE_FILENAME = "HR_Handbook.pdf"


def inspect_retrieval_scores():

    with SessionLocal() as db:

        for query in QUESTIONS:

            print("\n" + "=" * 80)
            print(f"QUESTION: {query}")
            print("=" * 80)

            results = hybrid_search(
                db=db,
                query=query,
                top_k=20,
                candidate_k=50,
            )

            # Keep results from the selected document.
            filtered_results = [
                chunk for chunk in results if chunk["filename"] == SOURCE_FILENAME
            ]

            if not filtered_results:
                print("No matching chunks found.")
                continue

            for rank, chunk in enumerate(filtered_results[:5], start=1):

                print(f"\nFinal Rank: {rank}")
                print(f"Reranker Score: {chunk['rerank_score']:.4f}")
                print(f"Original RRF Rank: {chunk.get('rrf_rank')}")
                print(f"Page Number: {chunk['page_number']}")
                print(f"Content: {chunk['content'][:350]}")

            print("\n")


if __name__ == "__main__":
    inspect_retrieval_scores()
