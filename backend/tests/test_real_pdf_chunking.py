from pathlib import Path

from app.ingestion.extractor import extract_pdf_pages
from app.ingestion.chunker import chunk_pages

pdf_directory = Path("data/raw")

for pdf_path in pdf_directory.glob("*.pdf"):

    print(f"\n{'=' * 60}")
    print(f"PDF: {pdf_path.name}")

    pages = extract_pdf_pages(str(pdf_path))

    chunks = chunk_pages(
        pages=pages,
        chunk_size=1000,
        overlap=150,
    )

    print("Pages extracted:", len(pages))
    print("Chunks generated:", len(chunks))

    print("Maximum chunk length:", max(len(chunk["content"]) for chunk in chunks))

    print("Empty chunks:", sum(1 for chunk in chunks if not chunk["content"].strip()))

    print("\nFirst 3 chunks:")

    for chunk in chunks[:3]:
        print(f"\nPage: {chunk['page_number']}")
        print(f"Length: {len(chunk['content'])}")
        print(f"Content:\n{chunk['content'][:300]}")
