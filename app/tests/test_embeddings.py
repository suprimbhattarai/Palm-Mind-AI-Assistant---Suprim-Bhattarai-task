import pytest

from app.services.embedding_service import (
    generate_embedding,
    generate_embeddings,
)


def test_generate_embedding_returns_384_dimensions():
    embedding = generate_embedding("Palm Mind AI Assistant")

    assert len(embedding) == 384
    assert all(isinstance(value, float) for value in embedding)


def test_generate_embedding_rejects_empty_text():
    with pytest.raises(ValueError):
        generate_embedding("")


def test_generate_embeddings_returns_correct_count():
    texts = [
        "Document ingestion API",
        "Conversational RAG API",
        "Interview scheduling",
    ]

    embeddings = generate_embeddings(texts)

    assert len(embeddings) == 3
    assert all(len(embedding) == 384 for embedding in embeddings)


def test_generate_embeddings_returns_empty_list():
    assert generate_embeddings([]) == []


def test_generate_embeddings_rejects_empty_item():
    with pytest.raises(ValueError):
        generate_embeddings(["Valid text", ""])
