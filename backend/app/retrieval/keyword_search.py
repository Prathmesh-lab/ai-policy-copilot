from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.chunk import DocumentChunk
from app.models.document import Document


def search_keyword_chunks(
    db: Session,
    query: str,
    top_k: int = 5,
    source_filename: str | None = None,
) -> list[dict]:
    """
    Search document chunks using PostgreSQL Full-Text Search.
    Optionally restrict results to a specific document.
    """

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    # Step 1: Convert document content into a PostgreSQL search vector.
    document_vector = func.to_tsvector(
        "english",
        DocumentChunk.content,
    )

    # Step 2: Convert the question into OR-based search terms.
    search_query = func.websearch_to_tsquery(
        "english",
        " OR ".join(query.split()),
    )

    # Step 3: Calculate keyword relevance.
    relevance_score = func.ts_rank(
        document_vector,
        search_query,
    ).label("relevance_score")

    # Step 4: Build the SQL query.
    statement = (
        select(
            DocumentChunk,
            Document.filename,
            relevance_score,
        )
        .join(
            Document,
            Document.id == DocumentChunk.document_id,
        )
        .where(document_vector.op("@@")(search_query))
    )

    # Step 5: Filter by filename before ranking and limiting.
    if source_filename is not None:
        statement = statement.where(Document.filename == source_filename)

    statement = statement.order_by(relevance_score.desc()).limit(top_k)

    results = db.execute(statement).all()

    # Step 6: Format the results.
    return [
        {
            "chunk_id": str(chunk.id),
            "content": chunk.content,
            "filename": filename,
            "page_number": chunk.page_number,
            "chunk_index": chunk.chunk_index,
            "relevance_score": float(score),
        }
        for chunk, filename, score in results
    ]
