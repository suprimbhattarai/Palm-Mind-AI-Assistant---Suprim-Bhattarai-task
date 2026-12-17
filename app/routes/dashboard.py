import logging

from fastapi import APIRouter
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.document import Document
from app.models.booking import InterviewBooking
from app.services.memory_service import get_redis_client
from app.services.vector_service import client as qdrant_client

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get("/stats")
def get_dashboard_stats():
    db = SessionLocal()

    stats = {
        "documents": None,
        "conversations": None,
        "bookings": None,
        "services": {
            "FastAPI": "Connected",
            "PostgreSQL": "Unavailable",
            "Redis": "Unavailable",
            "Qdrant": "Unavailable",
            "Google Gemini": (
                "Configured" if settings.GEMINI_API_KEY else "Not configured"
            ),
        },
    }

    # PostgreSQL health and database statistics
    try:
        db.execute(text("SELECT 1"))

        stats["documents"] = db.query(Document).count()
        stats["bookings"] = db.query(InterviewBooking).count()
        stats["services"]["PostgreSQL"] = "Connected"

    except SQLAlchemyError:
        logger.exception("Dashboard PostgreSQL check failed")

    finally:
        db.close()

    # Redis health and conversation count
    try:
        redis_client = get_redis_client()
        redis_client.ping()

        conversation_keys = redis_client.scan_iter(
            match="palm_mind:chat:*",
            count=100,
        )

        stats["conversations"] = sum(1 for _ in conversation_keys)
        stats["services"]["Redis"] = "Connected"

    except Exception:
        logger.exception("Dashboard Redis check failed")

    # Qdrant health check
    try:
        qdrant_client.get_collections()
        stats["services"]["Qdrant"] = "Connected"

    except Exception:
        logger.exception("Dashboard Qdrant check failed")

    return stats
