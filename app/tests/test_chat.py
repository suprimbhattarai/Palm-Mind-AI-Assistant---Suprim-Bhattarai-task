from fastapi.testclient import TestClient
from redis.exceptions import RedisError

from app.main import app

client = TestClient(app)


def test_chat_creates_new_session(monkeypatch):
    saved_messages = []

    monkeypatch.setattr(
        "app.routes.chat.get_conversation_history",
        lambda session_id: [],
    )

    monkeypatch.setattr(
        "app.routes.chat.answer_question",
        lambda question, conversation_history: {
            "answer": "Hello! How can I help?",
            "sources": [],
        },
    )

    monkeypatch.setattr(
        "app.routes.chat.save_message",
        lambda session_id, role, content: saved_messages.append(
            (session_id, role, content)
        ),
    )

    response = client.post(
        "/chat/",
        json={"message": "Hello"},
    )

    assert response.status_code == 200

    data = response.json()
    assert data["session_id"]
    assert data["answer"] == "Hello! How can I help?"
    assert data["sources"] == []

    assert len(saved_messages) == 2
    assert saved_messages[0][1] == "user"
    assert saved_messages[1][1] == "assistant"


def test_chat_reuses_existing_session(monkeypatch):
    previous_history = [{"role": "user", "content": "What is Palm Mind?"}]

    received_history = {}

    monkeypatch.setattr(
        "app.routes.chat.get_conversation_history",
        lambda session_id: previous_history,
    )

    def fake_answer_question(question, conversation_history):
        received_history["history"] = conversation_history

        return {
            "answer": "It is an intelligent document processing application.",
            "sources": [],
        }

    monkeypatch.setattr(
        "app.routes.chat.answer_question",
        fake_answer_question,
    )

    monkeypatch.setattr(
        "app.routes.chat.save_message",
        lambda session_id, role, content: None,
    )

    response = client.post(
        "/chat/",
        json={
            "message": "Tell me more.",
            "session_id": "existing-session-001",
        },
    )

    assert response.status_code == 200
    assert response.json()["session_id"] == "existing-session-001"
    assert received_history["history"] == previous_history


def test_chat_rejects_empty_message():
    response = client.post(
        "/chat/",
        json={"message": ""},
    )

    assert response.status_code == 422


def test_chat_returns_503_when_redis_fails(monkeypatch):
    def fake_history(session_id):
        raise RedisError("Redis unavailable")

    monkeypatch.setattr(
        "app.routes.chat.get_conversation_history",
        fake_history,
    )

    response = client.post(
        "/chat/",
        json={"message": "Hello"},
    )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Conversation memory is temporarily unavailable."
    )


def test_chat_returns_500_when_processing_fails(monkeypatch):
    monkeypatch.setattr(
        "app.routes.chat.get_conversation_history",
        lambda session_id: [],
    )

    def fake_answer_question(question, conversation_history):
        raise RuntimeError("Unexpected processing error")

    monkeypatch.setattr(
        "app.routes.chat.answer_question",
        fake_answer_question,
    )

    response = client.post(
        "/chat/",
        json={"message": "Hello"},
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "An error occurred while processing your question."
    )
