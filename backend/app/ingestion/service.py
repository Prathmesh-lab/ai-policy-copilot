import hashlib
from pathlib import Path

from app.core.database import SessionLocal
from app.models.document import Document
from app.models.chunk import DocumentChunk

from app.ingestion.extractor import extract_pdf_pages
from app.ingestion.chunker import chunk_pages
from app.ingestion.embedding import generate_embeddings


def calculate_file_hash(file_path: Path) -> str:
    """Calculate SHA-256 hash of a PDF file."""

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for block in iter(lambda: file.read(4096), b""):
            sha256.update(block)

    return sha256.hexdigest()


def ingest_pdf(pdf_path: str) -> dict:
    """Extract, chunk, embed and store a PDF in PostgreSQL."""

    file_path = Path(pdf_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"PDF not found: {file_path}")

    # Step 1: Calculate file hash
    file_hash = calculate_file_hash(file_path)

    # Step 2: Check for duplicate document
    with SessionLocal() as db:
        existing_document = (
            db.query(Document).filter(Document.file_hash == file_hash).first()
        )

        if existing_document:
            return {
                "status": "duplicate",
                "filename": existing_document.filename,
                "message": "This document has already been ingested.",
            }

    # Step 3: Extract PDF text
    pages = extract_pdf_pages(str(file_path))

    if not pages:
        raise ValueError("No readable text found in the PDF.")

    # Step 4: Generate chunks
    chunks = chunk_pages(pages)

    if not chunks:
        raise ValueError("No chunks generated from the PDF.")

    # Step 5: Generate embeddings in batches
    texts = [chunk["content"] for chunk in chunks]
    embeddings = generate_embeddings(texts)

    if len(embeddings) != len(chunks):
        raise ValueError("Embedding count does not match chunk count.")

    # Step 6: Save document and chunks in one transaction
    with SessionLocal() as db:
        try:
            document = Document(
                filename=file_path.name,
                file_path=str(file_path.resolve()),
                file_hash=file_hash,
                status="processed",
            )

            db.add(document)
            db.flush()

            chunk_records = []

            for chunk, embedding in zip(chunks, embeddings):
                chunk_records.append(
                    DocumentChunk(
                        document_id=document.id,
                        chunk_index=chunk["chunk_index"],
                        content=chunk["content"],
                        page_number=chunk["page_number"],
                        embedding=embedding,
                        metadata_={},
                    )
                )

            db.add_all(chunk_records)
            db.commit()

            return {
                "status": "success",
                "filename": file_path.name,
                "pages": len(pages),
                "chunks": len(chunks),
                "embeddings": len(embeddings),
                "message": "PDF successfully ingested.",
            }

        except Exception:
            db.rollback()
            raise
