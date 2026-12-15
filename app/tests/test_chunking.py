import pytest

from app.services.chunking import (
    fixed_size_chunking,
    recursive_character_chunking,
)

SAMPLE_TEXT = (
    "Palm Mind AI Assistant processes documents. "
    "It extracts text from PDF and TXT files. "
    "It generates embeddings for semantic search. "
    "Qdrant stores document vectors."
)


def test_fixed_size_chunking_returns_chunks():
    chunks = fixed_size_chunking(
        SAMPLE_TEXT,
        chunk_size=50,
        chunk_overlap=10,
    )

    assert len(chunks) > 1
    assert all(chunk for chunk in chunks)


def test_fixed_size_chunking_respects_size():
    chunks = fixed_size_chunking(
        SAMPLE_TEXT,
        chunk_size=50,
        chunk_overlap=10,
    )

    assert all(len(chunk) <= 50 for chunk in chunks)


def test_fixed_size_chunking_invalid_parameters():
    with pytest.raises(ValueError):
        fixed_size_chunking(SAMPLE_TEXT, chunk_size=10, chunk_overlap=10)


def test_recursive_chunking_returns_chunks():
    chunks = recursive_character_chunking(
        SAMPLE_TEXT,
        chunk_size=50,
        chunk_overlap=10,
    )

    assert len(chunks) > 1
    assert all(chunk for chunk in chunks)


def test_recursive_chunking_respects_size():
    chunks = recursive_character_chunking(
        SAMPLE_TEXT,
        chunk_size=50,
        chunk_overlap=10,
    )

    assert all(len(chunk) <= 50 for chunk in chunks)


def test_empty_text_returns_empty_list():
    assert fixed_size_chunking("") == []
    assert recursive_character_chunking("") == []
