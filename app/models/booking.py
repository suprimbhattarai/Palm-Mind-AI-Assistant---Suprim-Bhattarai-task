import uuid

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy import Column, String, DateTime

from app.core.database import Base


class InterviewBooking(Base):
    __tablename__ = "interview_bookings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    booking_request_id = Column(
        UUID(as_uuid=True),
        unique=True,
        nullable=True,
    )

    candidate_name = Column(String(255), nullable=False)
    candidate_email = Column(String(255), nullable=False)

    interview_datetime = Column(
        DateTime(timezone=True),
        nullable=False,
    )

    status = Column(
        String(50),
        nullable=False,
        default="confirmed",
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
