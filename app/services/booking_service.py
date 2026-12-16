import uuid

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.models.booking import InterviewBooking
from app.schemas.booking import BookingDetails
from app.services.booking_intent_service import extract_booking_information
from app.services.memory_service import (
    get_booking_draft,
    save_booking_draft,
    clear_booking_draft,
)


def create_booking(
    db: Session,
    booking_details: BookingDetails,
    booking_request_id: uuid.UUID,
) -> InterviewBooking:
    """Create a booking once, reusing an existing booking for repeated requests."""

    existing_booking = (
        db.query(InterviewBooking)
        .filter_by(booking_request_id=booking_request_id)
        .one_or_none()
    )

    if existing_booking:
        return existing_booking

    booking = InterviewBooking(
        booking_request_id=booking_request_id,
        candidate_name=booking_details.candidate_name,
        candidate_email=booking_details.candidate_email,
        interview_datetime=booking_details.interview_datetime,
        status="confirmed",
    )

    try:
        db.add(booking)
        db.commit()
        db.refresh(booking)
        return booking

    except IntegrityError:
        db.rollback()

        # Another request may have inserted this booking simultaneously.
        existing_booking = (
            db.query(InterviewBooking)
            .filter_by(booking_request_id=booking_request_id)
            .one_or_none()
        )

        if existing_booking:
            return existing_booking

        raise

    except SQLAlchemyError:
        db.rollback()
        raise


def _is_booking_trigger(message: str) -> bool:
    """Check whether a message may be about interview scheduling."""

    keywords = (
        "interview",
        "schedule",
        "book",
        "booking",
        "appointment",
    )

    message_lower = message.lower()
    return any(keyword in message_lower for keyword in keywords)


def _get_missing_fields(draft: dict) -> list[str]:
    """Return the required booking fields that are still missing."""

    required_fields = {
        "candidate_name": "your full name",
        "candidate_email": "your email address",
        "interview_datetime": (
            "your preferred interview date and time, including timezone"
        ),
    }

    return [
        description
        for field, description in required_fields.items()
        if not draft.get(field)
    ]


def _is_confirmation(message: str) -> bool:
    """Recognize an explicit confirmation response."""

    return message.strip().lower() in {
        "yes",
        "yes please",
        "confirm",
        "confirmed",
        "i confirm",
        "looks good",
        "that is correct",
        "that's correct",
        "correct",
        "proceed",
    }


def _is_cancellation(message: str) -> bool:
    """Recognize an explicit cancellation response."""

    return message.strip().lower() in {
        "no",
        "no thanks",
        "cancel",
        "cancel it",
        "do not book",
        "don't book",
        "stop",
    }


def handle_booking_message(
    db: Session,
    session_id: str,
    message: str,
    conversation_history: list[dict[str, str]],
) -> dict | None:
    """
    Handle interview scheduling.

    Returns None when the message should be handled by normal RAG.
    Returns an answer dictionary when it belongs to the booking flow.
    """

    draft = get_booking_draft(session_id)

    # Handle an explicit response to a pending confirmation.
    if draft and draft.get("status") == "awaiting_confirmation":

        if _is_confirmation(message):
            # Keep the same request ID across retries.
            try:
                booking_request_id = uuid.UUID(str(draft.get("booking_request_id")))
            except (ValueError, TypeError, AttributeError):
                booking_request_id = uuid.uuid4()
                draft["booking_request_id"] = str(booking_request_id)
                save_booking_draft(session_id, draft)

            booking_details = BookingDetails.model_validate(draft)

            booking = create_booking(
                db=db,
                booking_details=booking_details,
                booking_request_id=booking_request_id,
            )

            # Clear Redis only after PostgreSQL has successfully saved
            # or retrieved the booking.
            clear_booking_draft(session_id)

            return {
                "answer": (
                    "Your interview has been successfully booked!\n\n"
                    f"**Candidate:** {booking.candidate_name}\n"
                    f"**Email:** {booking.candidate_email}\n"
                    f"**Interview:** {booking.interview_datetime.isoformat()}\n"
                    f"**Booking ID:** {booking.id}\n"
                    "**Status:** Confirmed"
                ),
                "sources": [],
            }

        if _is_cancellation(message):
            clear_booking_draft(session_id)

            return {
                "answer": (
                    "Your interview booking request has been cancelled. "
                    "No booking was saved."
                ),
                "sources": [],
            }

    # Avoid calling Gemini's extraction service for ordinary messages
    # when there is no active booking draft.
    if not draft and not _is_booking_trigger(message):
        return None

    extracted = extract_booking_information(
        message=message,
        conversation_history=conversation_history,
        booking_draft=draft,
    )

    if not extracted["booking_intent"]:
        return None

    # Keep previously collected values and the original request ID.
    updated_draft = dict(draft or {})
    updated_draft.setdefault("booking_request_id", str(uuid.uuid4()))

    for field in (
        "candidate_name",
        "candidate_email",
        "interview_datetime",
    ):
        value = extracted.get(field)

        if value is not None and str(value).strip():
            updated_draft[field] = value

    updated_draft["status"] = "collecting"

    # Ask for any missing information.
    missing_fields = _get_missing_fields(updated_draft)

    if missing_fields:
        save_booking_draft(session_id, updated_draft)

        missing_text = "\n".join(f"- {field}" for field in missing_fields)

        return {
            "answer": (
                "I'd be happy to help schedule your interview. "
                "I still need the following information:\n\n"
                f"{missing_text}\n\n"
                "Please provide the missing details. For the interview "
                "date and time, include your timezone (for example, "
                "2027-01-15 10:30 +05:45)."
            ),
            "sources": [],
        }

    # Validate all collected information before asking for confirmation.
    try:
        validated = BookingDetails.model_validate(updated_draft)

    except ValidationError as exc:
        save_booking_draft(session_id, updated_draft)

        invalid_fields = {
            str(error["loc"][0]) for error in exc.errors() if error.get("loc")
        }

        messages = []

        if "candidate_name" in invalid_fields:
            messages.append("Please provide a valid full name.")

        if "candidate_email" in invalid_fields:
            messages.append("Please provide a valid email address.")

        if "interview_datetime" in invalid_fields:
            messages.append(
                "Please provide a valid future interview date and time "
                "with a timezone offset."
            )

        return {
            "answer": (
                "I need you to correct some booking information:\n\n"
                + "\n".join(f"- {item}" for item in messages)
            ),
            "sources": [],
        }

    # Preserve the request ID because model_dump() only returns schema fields.
    booking_request_id = updated_draft["booking_request_id"]

    updated_draft = validated.model_dump(mode="json")
    updated_draft["booking_request_id"] = booking_request_id
    updated_draft["status"] = "awaiting_confirmation"

    save_booking_draft(session_id, updated_draft)

    return {
        "answer": (
            "Please review your interview booking details:\n\n"
            f"**Candidate:** {validated.candidate_name}\n"
            f"**Email:** {validated.candidate_email}\n"
            f"**Interview:** {validated.interview_datetime.isoformat()}\n\n"
            "Would you like me to confirm and save this booking? "
            "Please reply **Yes** to confirm or **No** to cancel."
        ),
        "sources": [],
    }
