
def get_overlap_text(text: str, overlap: int) -> str:
    """Return the last words of text, within the overlap character limit."""
    if overlap == 0:
        return ""

    words = text.split()
    selected_words = []
    current_length = 0

    for word in reversed(words):
        added_length = len(word) + (1 if selected_words else 0)

        if current_length + added_length > overlap:
            break

        selected_words.append(word)
        current_length += added_length

    return " ".join(reversed(selected_words))


def split_long_paragraph(
    paragraph: str,
    chunk_size: int,
    overlap: int,
) -> list[str]:
    """Split a long paragraph into word-based chunks."""
    words = paragraph.split()
    result = []
    start = 0

    while start < len(words):
        current_words = []
        current_length = 0
        end = start

        # Add whole words until the next word would exceed chunk_size.
        while end < len(words):
            word = words[end]
            added_length = len(word) + (1 if current_words else 0)

            if current_length + added_length > chunk_size:
                break

            current_words.append(word)
            current_length += added_length
            end += 1

        # A single word longer than chunk_size cannot be preserved
        # as one word while also respecting the size limit.
        if end == start:
            raise ValueError(
                f"A word exceeds the chunk_size of {chunk_size} characters."
            )

        result.append(" ".join(current_words))

        if end == len(words):
            break

        # Move backwards to include whole-word overlap in the next chunk.
        next_start = end
        overlap_length = 0

        while next_start > start:
            word = words[next_start - 1]
            added_length = len(word) + (1 if overlap_length else 0)

            if overlap_length + added_length > overlap:
                break

            overlap_length += added_length
            next_start -= 1

        # Ensure the algorithm always makes progress.
        start = next_start if next_start > start else end

    return result


def chunk_pages(
    pages: list[dict],
    chunk_size: int = 1000,
    overlap: int = 150,
) -> list[dict]:

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size - 1.")

    chunks = []
    chunk_index = 0

    for page in pages:
        page_number = page["page_number"]
        text = page["text"].strip()

        paragraphs = [
            paragraph.strip()
            for paragraph in text.split("\n\n")
            if paragraph.strip()
        ]

        current_chunk = ""

        for paragraph in paragraphs:

            # Handle paragraphs that are larger than chunk_size.
            if len(paragraph) > chunk_size:

                if current_chunk:
                    chunks.append({
                        "chunk_index": chunk_index,
                        "page_number": page_number,
                        "content": current_chunk,
                    })
                    chunk_index += 1

                long_chunks = split_long_paragraph(
                    paragraph,
                    chunk_size,
                    overlap,
                )

                # Save all pieces except the last one.
                # Keep the last piece in current_chunk so the next
                # paragraph can be added to it if space permits.
                for piece in long_chunks[:-1]:
                    chunks.append({
                        "chunk_index": chunk_index,
                        "page_number": page_number,
                        "content": piece,
                    })
                    chunk_index += 1

                current_chunk = long_chunks[-1]
                continue

            # Try adding the paragraph to the current chunk.
            separator = "\n\n" if current_chunk else ""
            candidate = current_chunk + separator + paragraph

            if len(candidate) <= chunk_size:
                current_chunk = candidate

            else:
                # Save the current chunk only if it is not empty.
                if current_chunk:
                    chunks.append({
                        "chunk_index": chunk_index,
                        "page_number": page_number,
                        "content": current_chunk,
                    })
                    chunk_index += 1

                # Carry over the ending words where possible.
                overlap_text = get_overlap_text(current_chunk, overlap)

                separator = "\n\n" if overlap_text else ""
                candidate = overlap_text + separator + paragraph

                # Never allow overlap to push the chunk over its limit.
                if len(candidate) <= chunk_size:
                    current_chunk = candidate
                else:
                    current_chunk = paragraph

        # Save the final chunk for this page.
        if current_chunk:
            chunks.append({
                "chunk_index": chunk_index,
                "page_number": page_number,
                "content": current_chunk,
            })
            chunk_index += 1

    return chunks
