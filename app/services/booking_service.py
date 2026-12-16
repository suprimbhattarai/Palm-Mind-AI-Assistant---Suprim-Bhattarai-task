from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.models.booking import InterviewBooking
from app.schemas.booking import BookingDetails


def create_booking(
    db: Session,
    booking_details: BookingDetails,
) -> InterviewBooking:
    """
    Save a validated interview booking to PostgreSQL.
    """

    booking = InterviewBooking(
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

    except SQLAlchemyError:
        db.rollback()
        raise
