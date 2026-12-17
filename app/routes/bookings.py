import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.booking import InterviewBooking
from app.schemas.booking import BookingResponse

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/", response_model=list[BookingResponse])
def get_bookings(db: Session = Depends(get_db)):
    """Retrieve all interview bookings."""

    try:
        return (
            db.query(InterviewBooking)
            .order_by(InterviewBooking.created_at.desc())
            .all()
        )
    except SQLAlchemyError as exc:
        logger.exception("Failed to retrieve interview bookings")
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve bookings.",
        ) from exc


@router.patch("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: UUID,
    db: Session = Depends(get_db),
):
    """Cancel an existing interview booking."""

    try:
        booking = db.get(InterviewBooking, booking_id)

        if booking is None:
            raise HTTPException(
                status_code=404,
                detail="Booking not found.",
            )

        if booking.status == "cancelled":
            return booking

        booking.status = "cancelled"

        db.commit()
        db.refresh(booking)

        return booking

    except HTTPException:
        raise

    except SQLAlchemyError as exc:
        db.rollback()
        logger.exception("Failed to cancel interview booking")
        raise HTTPException(
            status_code=500,
            detail="Could not cancel booking.",
        ) from exc
