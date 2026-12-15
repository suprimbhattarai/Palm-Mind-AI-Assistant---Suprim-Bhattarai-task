import os
import tempfile
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.schemas.document import DocumentResponse
from app.services.document_service import process_document

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


MAX_FILE_SIZE = 10 * 1024 * 1024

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
    """Upload and process a PDF or TXT document."""

    extension = os.path.splitext(file.filename or "")[1].lower()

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
        file_content = file.file.read()

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty.",
            )

        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Maximum upload size is 10 MB.",
            )

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension,
        ) as temp_file:
            temp_file.write(file_content)
            temp_path = temp_file.name

        document = process_document(
            db=db,
            document_id=document_id,
            file_path=temp_path,
            filename=os.path.basename(file.filename or "document"),
            file_type=extension.lstrip("."),
            file_size=len(file_content),
            chunking_strategy=chunking_strategy,
        )

        return document

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(exc)}",
        ) from exc

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        file.file.close()
