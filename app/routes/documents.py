import logging
import os
import tempfile
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.schemas.document import DocumentResponse
from app.services.document_service import process_document

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)

MAX_FILE_SIZE = 10 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024

ALLOWED_EXTENSIONS = {".pdf", ".txt"}


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@router.post("/upload", response_model=DocumentResponse)
def upload_document(
    file: UploadFile = File(...),
    chunking_strategy: str = Form("recursive"),
    db: Session = Depends(get_db),
):
    """Upload and process a PDF or TXT document safely."""

    filename = os.path.basename(file.filename or "document")
    extension = os.path.splitext(filename)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported.",
        )

    if chunking_strategy not in {"fixed", "recursive"}:
        raise HTTPException(
            status_code=400,
            detail="Chunking strategy must be 'fixed' or 'recursive'.",
        )

    document_id = uuid.uuid4()
    temp_path = None

    try:
        total_size = 0
        first_bytes = b""

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension,
        ) as temp_file:
            temp_path = temp_file.name

            while True:
                chunk = file.file.read(CHUNK_SIZE)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="Maximum upload size is 10 MB.",
                    )

                if len(first_bytes) < 1024:
                    first_bytes += chunk[: 1024 - len(first_bytes)]

                temp_file.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty.",
            )

        # Verify that the content matches the declared extension.
        if extension == ".pdf" and b"%PDF-" not in first_bytes:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file does not contain a valid PDF header.",
            )

        if extension == ".txt" and b"\x00" in first_bytes:
            raise HTTPException(
                status_code=400,
                detail="The uploaded TXT file appears to contain binary data.",
            )

        document = process_document(
            db=db,
            document_id=document_id,
            file_path=temp_path,
            filename=filename,
            file_type=extension.lstrip("."),
            file_size=total_size,
            chunking_strategy=chunking_strategy,
        )

        return document

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Document processing failed for file: %s",
            filename,
        )

        raise HTTPException(
            status_code=500,
            detail="Document processing failed. Please try again.",
        ) from None

    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                logger.exception(
                    "Could not remove temporary file: %s",
                    temp_path,
                )

        file.file.close()
