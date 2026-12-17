import re
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, field_validator
from uuid import UUID


class BookingDetails(BaseModel):
    """Validate the complete interview booking information."""

    candidate_name: str = Field(
        min_length=2,
        max_length=255,
        description="Candidate's full name",
    )

    candidate_email: str = Field(
        max_length=255,
        description="Candidate's email address",
    )

    interview_datetime: datetime = Field(
        description="Interview date and time, including timezone",
    )

    @field_validator("candidate_name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()

        if len(value) < 2:
            raise ValueError("Candidate name must contain at least 2 characters.")

        return value

    @field_validator("candidate_email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip().lower()

        email_pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

        if not re.fullmatch(email_pattern, value):
            raise ValueError("Please provide a valid email address.")

        return value

    @field_validator("interview_datetime")
    @classmethod
    def validate_interview_datetime(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Interview date and time must include a timezone.")

        if value <= datetime.now(timezone.utc):
            raise ValueError("Interview date and time must be in the future.")

        return value


class BookingResponse(BaseModel):
    """Booking information returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_name: str
    candidate_email: str
    interview_datetime: datetime
    status: str
