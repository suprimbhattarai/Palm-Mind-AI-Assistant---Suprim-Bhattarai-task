def fixed_size_chunking(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> list[str]:
    """Split text into fixed-size overlapping chunks."""

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be non-negative and smaller than chunk_size."
        )

    text = text.strip()

    if not text:
        return []

    chunks = []
    step = chunk_size - chunk_overlap

    for start in range(0, len(text), step):
        chunk = text[start : start + chunk_size].strip()

        if chunk:
            chunks.append(chunk)

    return chunks


def recursive_character_chunking(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
    separators: list[str] | None = None,
) -> list[str]:
    """
    Split text recursively using natural boundaries.

    Prioritizes paragraphs, lines, sentences, words,
    and finally individual characters.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be non-negative and smaller than chunk_size."
        )

    if separators is None:
        separators = ["\n\n", "\n", ". ", " ", ""]

    text = text.strip()

    if not text:
        return []

    if len(text) <= chunk_size:
        return [text]

    separator = next(
        (item for item in separators if item == "" or item in text),
        "",
    )

    if separator:
        pieces = text.split(separator)
    else:
        pieces = list(text)

    chunks = []
    current = ""

    for piece in pieces:
        piece = piece.strip()

        if not piece:
            continue

        if len(piece) > chunk_size:
            if current:
                chunks.append(current)
                current = ""

            remaining = separators[separators.index(separator) + 1 :]

            if remaining:
                chunks.extend(
                    recursive_character_chunking(
                        piece,
                        chunk_size,
                        chunk_overlap,
                        remaining,
                    )
                )
            else:
                chunks.extend(
                    fixed_size_chunking(
                        piece,
                        chunk_size,
                        chunk_overlap,
                    )
                )

            continue

        candidate = (
            f"{current}{separator}{piece}"
            if current and separator
            else f"{current}{piece}"
        )

        if len(candidate) <= chunk_size:
            current = candidate
        else:
            if current:
                chunks.append(current)

            overlap = current[-chunk_overlap:] if chunk_overlap else ""

            current = f"{overlap}{separator}{piece}".strip()

            if len(current) > chunk_size:
                current = piece

    if current:
        chunks.append(current)

    # Remove accidental duplicates while preserving order.
    return list(dict.fromkeys(chunks))


def chunk_text(
    text: str,
    strategy: str = "recursive",
    chunk_size: int = 500,
    chunk_overlap: int = 50,
) -> list[str]:
    """Choose the requested chunking strategy."""

    if strategy == "fixed":
        return fixed_size_chunking(
            text,
            chunk_size,
            chunk_overlap,
        )

    if strategy == "recursive":
        return recursive_character_chunking(
            text,
            chunk_size,
            chunk_overlap,
        )

    raise ValueError("Invalid chunking strategy. Use 'fixed' or 'recursive'.")
