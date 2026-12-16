from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.document import Document
from app.services.text_extractor import extract_text
from app.services.chunking import chunk_text
from app.services.embedding_service import generate_embeddings
from app.services.vector_service import (
    store_chunks,
    delete_document_vectors,
)


def process_document(
    db: Session,
    document_id: UUID,
    file_path: str,
    filename: str,
    file_type: str,
    file_size: int,
    chunking_strategy: str,
) -> Document:
    """
    Extract, chunk, embed and store a document.

    PostgreSQL stores document metadata.
    Qdrant stores document chunks and embeddings.
    """

    document = Document(
        id=document_id,
        filename=filename,
        file_type=file_type,
        file_size=file_size,
        status="processing",
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    try:
        extracted_text = extract_text(file_path)

        chunks = chunk_text(
            extracted_text,
            strategy=chunking_strategy,
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
        )

        if not chunks:
            raise ValueError("Document produced no text chunks.")

        embeddings = generate_embeddings(chunks)

        if len(embeddings) != len(chunks):
            raise RuntimeError("Embedding count does not match chunk count.")

        stored_count = store_chunks(
            document_id=str(document_id),
            filename=filename,
            chunks=chunks,
            embeddings=embeddings,
        )

        if stored_count != len(chunks):
            raise RuntimeError("Not all document chunks were stored.")

        document.status = "completed"
        document.chunk_count = stored_count
        document.error_message = None

        db.commit()
        db.refresh(document)

        return document

    except Exception as exc:
        db.rollback()
        try:
            delete_document_vectors(str(document_id))
        except Exception:
            pass

        try:
            failed_document = db.get(Document, document_id)

            if failed_document is not None:
                failed_document.status = "failed"
                failed_document.error_message = str(exc)[:2000]
                failed_document.chunk_count = 0

                db.commit()

        except Exception:
            db.rollback()

        raise
