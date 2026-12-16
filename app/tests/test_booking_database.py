import uuid
from datetime import datetime, timedelta, timezone

from app.core.database import SessionLocal
from app.models.booking import InterviewBooking
from app.schemas.booking import BookingDetails
from app.services.booking_service import create_booking


def test_create_booking_is_idempotent_in_postgres():
    request_id = uuid.uuid4()

    booking_details = BookingDetails(
        candidate_name="Idempotency Test Candidate",
        candidate_email="idempotency-test@example.com",
        interview_datetime=datetime.now(timezone.utc) + timedelta(days=2),
    )

    db = SessionLocal()

    try:
        first_booking = create_booking(
            db=db,
            booking_details=booking_details,
            booking_request_id=request_id,
        )

        second_booking = create_booking(
            db=db,
            booking_details=booking_details,
            booking_request_id=request_id,
        )

        matching_count = (
            db.query(InterviewBooking).filter_by(booking_request_id=request_id).count()
        )

        assert first_booking.id == second_booking.id
        assert matching_count == 1

    finally:
        db.query(InterviewBooking).filter_by(booking_request_id=request_id).delete(
            synchronize_session=False
        )

        db.commit()
        db.close()
