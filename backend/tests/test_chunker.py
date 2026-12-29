import re

from app.ingestion.chunker import chunk_pages, split_long_paragraph

# Test 1: Create a long paragraph.
long_text = " ".join([f"word{i}" for i in range(1, 81)])

# Test the helper function directly.
parts = split_long_paragraph(
    paragraph=long_text,
    chunk_size=100,
    overlap=20,
)

for index, part in enumerate(parts):
    print(f"\nPart {index}:")
    print(repr(part))

    assert len(part) <= 100
    assert not re.search(r"word\d+word\d+", part), f"Joined words detected: {part}"

# Test 2: Test the complete chunking function.
pages = [
    {"page_number": 1, "text": long_text},
    {"page_number": 2, "text": "This is content from page two."},
]

chunks = chunk_pages(
    pages=pages,
    chunk_size=100,
    overlap=20,
)

# Check 1: No chunk exceeds the limit.
assert all(len(chunk["content"]) <= 100 for chunk in chunks)

# Check 2: No empty chunks.
assert all(chunk["content"].strip() for chunk in chunks)

# Check 3: Chunk indexes are sequential.
assert [c["chunk_index"] for c in chunks] == list(range(len(chunks)))

# Check 4: Page numbers are preserved.
assert all(chunk["page_number"] == 1 for chunk in chunks[:-1])
assert chunks[-1]["page_number"] == 2

# Check 5: No joined words in final chunks.
for chunk in chunks:
    assert not re.search(
        r"word\d+word\d+", chunk["content"]
    ), f"Joined words detected: {chunk['content']}"

print("\nAll validation checks passed!")
