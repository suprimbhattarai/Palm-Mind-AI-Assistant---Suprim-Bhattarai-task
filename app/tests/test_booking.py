from datetime import datetime
from types import SimpleNamespace

import pytest

from app.services import booking_service

FUTURE_DATETIME = "2027-01-15T10:30:00+05:45"


def test_non_booking_message_returns_none(monkeypatch):
    monkeypatch.setattr(
        booking_service,
        "get_booking_draft",
        lambda session_id: None,
    )

    result = booking_service.handle_booking_message(
        db=None,
        session_id="test-session",
        message="What is artificial intelligence?",
        conversation_history=[],
    )

    assert result is None


def test_booking_request_asks_for_missing_information(monkeypatch):
    saved_drafts = []

    monkeypatch.setattr(
        booking_service,
        "get_booking_draft",
        lambda session_id: None,
    )

    monkeypatch.setattr(
        booking_service,
        "extract_booking_information",
        lambda **kwargs: {
            "booking_intent": True,
            "candidate_name": "John Doe",
            "candidate_email": None,
            "interview_datetime": None,
        },
    )

    monkeypatch.setattr(
        booking_service,
        "save_booking_draft",
        lambda session_id, draft: saved_drafts.append(draft.copy()),
    )

    result = booking_service.handle_booking_message(
        db=None,
        session_id="test-session",
        message="I want to schedule an interview. My name is John Doe.",
        conversation_history=[],
    )

    assert "email address" in result["answer"]
    assert "date and time" in result["answer"]
    assert saved_drafts[0]["candidate_name"] == "John Doe"
    assert saved_drafts[0]["status"] == "collecting"


def test_complete_booking_details_ask_for_confirmation(monkeypatch):
    saved_drafts = []

    monkeypatch.setattr(
        booking_service,
        "get_booking_draft",
        lambda session_id: None,
    )

    monkeypatch.setattr(
        booking_service,
        "extract_booking_information",
        lambda **kwargs: {
            "booking_intent": True,
            "candidate_name": "John Doe",
            "candidate_email": "john@example.com",
            "interview_datetime": FUTURE_DATETIME,
        },
    )

    monkeypatch.setattr(
        booking_service,
        "save_booking_draft",
        lambda session_id, draft: saved_drafts.append(draft.copy()),
    )

    result = booking_service.handle_booking_message(
        db=None,
        session_id="test-session",
        message="Book my interview. My name is John Doe.",
        conversation_history=[],
    )

    assert "Please review your interview booking details" in result["answer"]
    assert "John Doe" in result["answer"]
    assert "john@example.com" in result["answer"]
    assert "confirm" in result["answer"].lower()
    assert saved_drafts[0]["status"] == "awaiting_confirmation"


def test_invalid_email_is_rejected(monkeypatch):
    saved_drafts = []

    monkeypatch.setattr(
        booking_service,
        "get_booking_draft",
        lambda session_id: None,
    )

    monkeypatch.setattr(
        booking_service,
        "extract_booking_information",
        lambda **kwargs: {
            "booking_intent": True,
            "candidate_name": "John Doe",
            "candidate_email": "invalid-email",
            "interview_datetime": FUTURE_DATETIME,
        },
    )

    monkeypatch.setattr(
        booking_service,
        "save_booking_draft",
        lambda session_id, draft: saved_drafts.append(draft.copy()),
    )

    result = booking_service.handle_booking_message(
        db=None,
        session_id="test-session",
        message="Schedule an interview for me.",
        conversation_history=[],
    )

    assert "valid email address" in result["answer"]
    assert saved_drafts[0]["status"] == "collecting"


def test_booking_confirmation_saves_booking(monkeypatch):
    draft = {
        "candidate_name": "John Doe",
        "candidate_email": "john@example.com",
        "interview_datetime": FUTURE_DATETIME,
        "status": "awaiting_confirmation",
    }

    booking = SimpleNamespace(
        id="booking-test-123",
        candidate_name="John Doe",
        candidate_email="john@example.com",
        interview_datetime=datetime.fromisoformat(FUTURE_DATETIME),
    )

    created_bookings = []
    cleared_sessions = []

    monkeypatch.setattr(
        booking_service,
        "get_booking_draft",
        lambda session_id: draft,
    )

    monkeypatch.setattr(
        booking_service,
        "create_booking",
        lambda db, booking_details, booking_request_id: (
            created_bookings.append((booking_details, booking_request_id)) or booking
        ),
    )

    monkeypatch.setattr(
        booking_service,
        "clear_booking_draft",
        lambda session_id: cleared_sessions.append(session_id),
    )

    result = booking_service.handle_booking_message(
        db=None,
        session_id="test-session",
        message="Yes",
        conversation_history=[],
    )

    assert "successfully booked" in result["answer"]
    assert "John Doe" in result["answer"]
    assert len(created_bookings) == 1
    assert cleared_sessions == ["test-session"]
    assert result["sources"] == []


def test_booking_cancellation_clears_draft(monkeypatch):
    draft = {
        "candidate_name": "John Doe",
        "candidate_email": "john@example.com",
        "interview_datetime": FUTURE_DATETIME,
        "status": "awaiting_confirmation",
    }

    cleared_sessions = []

    monkeypatch.setattr(
        booking_service,
        "get_booking_draft",
        lambda session_id: draft,
    )

    monkeypatch.setattr(
        booking_service,
        "clear_booking_draft",
        lambda session_id: cleared_sessions.append(session_id),
    )

    result = booking_service.handle_booking_message(
        db=None,
        session_id="test-session",
        message="No",
        conversation_history=[],
    )

    assert "cancelled" in result["answer"]
    assert "No booking was saved" in result["answer"]
    assert cleared_sessions == ["test-session"]


def test_repeated_confirmation_reuses_same_booking(monkeypatch):
    import uuid

    request_id = str(uuid.uuid4())

    draft = {
        "candidate_name": "John Doe",
        "candidate_email": "john@example.com",
        "interview_datetime": FUTURE_DATETIME,
        "booking_request_id": request_id,
        "status": "awaiting_confirmation",
    }

    booking = SimpleNamespace(
        id="booking-test-123",
        candidate_name="John Doe",
        candidate_email="john@example.com",
        interview_datetime=datetime.fromisoformat(FUTURE_DATETIME),
    )

    created_bookings = []
    cleared_sessions = []

    monkeypatch.setattr(
        booking_service,
        "get_booking_draft",
        lambda session_id: draft,
    )

    def mock_create_booking(db, booking_details, booking_request_id):
        created_bookings.append(booking_request_id)
        return booking

    monkeypatch.setattr(
        booking_service,
        "create_booking",
        mock_create_booking,
    )

    monkeypatch.setattr(
        booking_service,
        "clear_booking_draft",
        lambda session_id: cleared_sessions.append(session_id),
    )

    first_result = booking_service.handle_booking_message(
        db=None,
        session_id="test-session",
        message="Yes",
        conversation_history=[],
    )

    second_result = booking_service.handle_booking_message(
        db=None,
        session_id="test-session",
        message="Yes",
        conversation_history=[],
    )

    assert len(created_bookings) == 2
    assert created_bookings[0] == created_bookings[1]
    assert str(created_bookings[0]) == request_id

    assert "successfully booked" in first_result["answer"]
    assert "successfully booked" in second_result["answer"]
