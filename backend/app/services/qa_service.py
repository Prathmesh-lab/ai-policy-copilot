from sqlalchemy.orm import Session

from app.retrieval.hybrid_search import hybrid_search
from app.generation.answer_generator import generate_answer
from app.retrieval.relevance_filter import filter_relevant_chunks
from app.generation.answerability_checker import check_answerability


def answer_question(
    db: Session,
    query: str,
    source_filename: str,
) -> dict:

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if not source_filename.strip():
        raise ValueError("Source filename cannot be empty.")

    # Step 1: Retrieve and rerank chunks from the selected document.
    retrieved_chunks = hybrid_search(
        db=db,
        query=query,
        top_k=5,
        candidate_k=20,
        source_filename=source_filename,
    )

    # Step 2: Remove clearly irrelevant passages.
    relevant_chunks = filter_relevant_chunks(
        retrieved_chunks,
        min_score=-3.0,
    )

    # Step 3: Check whether the passages contain sufficient evidence.
    selected_chunks = relevant_chunks[:5]

    answerability = check_answerability(
        query=query,
        chunks=selected_chunks,
    )

    # Step 4: Abstain if sufficient evidence is unavailable.
    if not answerability["answerable"]:
        return {
            "answer": (
                "I couldn't find sufficient information "
                "to answer this question in the selected policy document."
            ),
            "sources": [],
        }

    # Step 5: Generate the grounded answer.
    result = generate_answer(
        query=query,
        chunks=selected_chunks,
    )

    return result
