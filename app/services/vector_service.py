import uuid

from qdrant_client import QdrantClient, models

from app.core.config import settings

COLLECTION_NAME = settings.QDRANT_COLLECTION
VECTOR_SIZE = settings.EMBEDDING_DIMENSION


client = QdrantClient(
    host=settings.QDRANT_HOST,
    port=settings.QDRANT_PORT,
)


def create_collection() -> None:
    """Create the Qdrant collection if it does not exist."""

    collections = client.get_collections().collections

    collection_exists = any(
        collection.name == COLLECTION_NAME for collection in collections
    )

    if not collection_exists:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE,
            ),
        )


def store_chunks(
    document_id: str,
    filename: str,
    chunks: list[str],
    embeddings: list[list[float]],
) -> int:
    """Store document chunks and embeddings in Qdrant."""

    if len(chunks) != len(embeddings):
        raise ValueError("The number of chunks must match the number of embeddings.")

    if not chunks:
        return 0

    create_collection()

    points = []

    for index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        if len(embedding) != VECTOR_SIZE:
            raise ValueError(f"Embedding must contain {VECTOR_SIZE} dimensions.")

        points.append(
            models.PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding,
                payload={
                    "document_id": document_id,
                    "filename": filename,
                    "chunk_index": index,
                    "text": chunk,
                },
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True,
    )

    return len(points)


def search_similar_chunks(
    query_embedding: list[float],
    limit: int | None = None,
) -> list[dict]:
    """Retrieve the most relevant document chunks."""

    if len(query_embedding) != VECTOR_SIZE:
        raise ValueError(f"Query embedding must contain {VECTOR_SIZE} dimensions.")

    search_limit = limit or settings.TOP_K_RESULTS

    if search_limit <= 0:
        raise ValueError("Limit must be greater than zero.")

    create_collection()

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding,
        limit=search_limit,
        with_payload=True,
    ).points

    return [
        {
            "score": result.score,
            "text": result.payload.get("text"),
            "document_id": result.payload.get("document_id"),
            "filename": result.payload.get("filename"),
            "chunk_index": result.payload.get("chunk_index"),
        }
        for result in results
    ]


def delete_document_vectors(document_id: str) -> None:
    """Delete all vectors belonging to a document."""

    create_collection()

    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="document_id",
                        match=models.MatchValue(value=document_id),
                    )
                ]
            )
        ),
        wait=True,
    )
