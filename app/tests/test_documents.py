from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routes.documents import get_db
import app.routes.documents as documents_route


@pytest.fixture
def client():
    def override_get_db():
        yield None

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def fake_process_document(**kwargs):
    """Simulate successful document processing without using databases."""

    assert kwargs["file_path"]

    return SimpleNamespace(
        id=kwargs["document_id"],
        filename=kwargs["filename"],
        file_type=kwargs["file_type"],
        file_size=kwargs["file_size"],
        status="completed",
        chunk_count=2,
        created_at=datetime.now(timezone.utc),
    )


def test_upload_txt_success(client, monkeypatch):
    monkeypatch.setattr(
        documents_route,
        "process_document",
        fake_process_document,
    )

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "sample.txt",
                b"Palm Mind AI Assistant uses FastAPI and Qdrant.",
                "text/plain",
            )
        },
        data={"chunking_strategy": "recursive"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "sample.txt"
    assert data["file_type"] == "txt"
    assert data["status"] == "completed"
    assert data["chunk_count"] == 2


def test_upload_pdf_success(client, monkeypatch):
    monkeypatch.setattr(
        documents_route,
        "process_document",
        fake_process_document,
    )

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "sample.pdf",
                b"%PDF-1.4\nFake PDF content for mocked API testing.",
                "application/pdf",
            )
        },
        data={"chunking_strategy": "fixed"},
    )

    assert response.status_code == 200
    assert response.json()["filename"] == "sample.pdf"


def test_upload_unsupported_file(client):
    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "sample.docx",
                b"Unsupported document",
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == ("Only PDF and TXT files are supported.")


def test_upload_empty_file(client):
    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded file is empty."


def test_upload_invalid_chunking_strategy(client):
    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "sample.txt",
                b"Some test content.",
                "text/plain",
            )
        },
        data={"chunking_strategy": "invalid"},
    )

    assert response.status_code == 400
    assert "Chunking strategy" in response.json()["detail"]


def test_upload_file_too_large(client):
    large_content = b"a" * (10 * 1024 * 1024 + 1)

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "large.txt",
                large_content,
                "text/plain",
            )
        },
    )

    assert response.status_code == 413
    assert response.json()["detail"] == ("Maximum upload size is 10 MB.")
