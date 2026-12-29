from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.chunk import DocumentChunk
from app.models.document import Document
from app.ingestion.embedding import generate_embedding


def search_similar_chunks(
    db: Session,
    query: str,
    top_k: int = 5,
    source_filename: str | None = None,
) -> list[dict]:
    """Find the most relevant document chunks using vector similarity."""

    if not query.strip():
        raise ValueError("Query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    # Step 1: Convert the user's question into an embedding.
    query_embedding = generate_embedding(query)

    # Step 2: Build the vector similarity query.
    distance = DocumentChunk.embedding.cosine_distance(query_embedding).label(
        "distance"
    )

    statement = (
        select(
            DocumentChunk,
            Document.filename,
            distance,
        )
        .join(
            Document,
            Document.id == DocumentChunk.document_id,
        )
        .where(DocumentChunk.embedding.isnot(None))
    )

    # Step 3: Apply document filtering before retrieving top results.
    if source_filename is not None:
        statement = statement.where(Document.filename == source_filename)

    statement = statement.order_by(distance).limit(top_k)

    results = db.execute(statement).all()

    # Step 4: Format the results.
    retrieved_chunks = []

    for chunk, filename, distance_value in results:
        retrieved_chunks.append(
            {
                "chunk_id": str(chunk.id),
                "content": chunk.content,
                "filename": filename,
                "page_number": chunk.page_number,
                "chunk_index": chunk.chunk_index,
                "distance": float(distance_value),
            }
        )

    return retrieved_chunks
