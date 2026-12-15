def fixed_size_chunking(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> list[str]:
    """
    Split text into fixed-size character chunks.

    Consecutive chunks share a specified overlap.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative.")

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size.")

    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0
    step = chunk_size - chunk_overlap

    while start < len(text):
        chunk = text[start : start + chunk_size].strip()

        if chunk:
            chunks.append(chunk)

        start += step

    return chunks


def recursive_character_chunking(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
    separators: list[str] | None = None,
) -> list[str]:
    """
    Split text recursively using natural text boundaries.

    Prioritizes paragraphs, then lines, sentences, words,
    and finally individual characters.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative.")

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size.")

    if separators is None:
        separators = ["\n\n", "\n", ". ", " ", ""]

    text = text.strip()

    if not text:
        return []

    if len(text) <= chunk_size:
        return [text]

    separator = separators[-1]
    remaining_separators = []

    for index, candidate in enumerate(separators):
        if candidate == "" or candidate in text:
            separator = candidate
            remaining_separators = separators[index + 1 :]
            break

    if separator:
        splits = text.split(separator)
    else:
        splits = list(text)

    final_chunks = []
    current_chunk = ""

    for split in splits:
        piece = split.strip()

        if not piece:
            continue

        if len(piece) > chunk_size:
            if current_chunk:
                final_chunks.append(current_chunk)
                current_chunk = ""

            if remaining_separators:
                final_chunks.extend(
                    recursive_character_chunking(
                        piece,
                        chunk_size,
                        chunk_overlap,
                        remaining_separators,
                    )
                )
            else:
                final_chunks.extend(
                    fixed_size_chunking(
                        piece,
                        chunk_size,
                        chunk_overlap,
                    )
                )

            continue

        candidate_chunk = (
            f"{current_chunk}{separator}{piece}"
            if current_chunk and separator
            else f"{current_chunk}{piece}"
        )

        if len(candidate_chunk) <= chunk_size:
            current_chunk = candidate_chunk
        else:
            if current_chunk:
                final_chunks.append(current_chunk)

            overlap = current_chunk[-chunk_overlap:] if chunk_overlap else ""
            current_chunk = f"{overlap}{separator}{piece}".strip()

            if len(current_chunk) > chunk_size:
                current_chunk = piece

    if current_chunk:
        final_chunks.append(current_chunk)

    return [chunk for chunk in final_chunks if chunk]
