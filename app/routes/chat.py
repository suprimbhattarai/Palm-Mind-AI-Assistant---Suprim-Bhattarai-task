from uuid import uuid4

from fastapi import APIRouter, HTTPException
from redis.exceptions import RedisError
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import SessionLocal
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag_service import answer_question
from app.services.memory_service import (
    get_conversation_history,
    save_message,
)
from app.services.booking_service import handle_booking_message

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Handle document questions and interview booking conversations.
    """

    session_id = request.session_id or str(uuid4())
    db = SessionLocal()

    try:
        history = get_conversation_history(session_id)

        result = handle_booking_message(
            db=db,
            session_id=session_id,
            message=request.message,
            conversation_history=history,
        )

        if result is None:
            result = answer_question(
                question=request.message,
                conversation_history=history,
            )

        save_message(
            session_id=session_id,
            role="user",
            content=request.message,
        )

        save_message(
            session_id=session_id,
            role="assistant",
            content=result["answer"],
        )

        return ChatResponse(
            session_id=session_id,
            answer=result["answer"],
            sources=result.get("sources", []),
        )

    except RedisError as exc:
        raise HTTPException(
            status_code=503,
            detail="Conversation memory is temporarily unavailable.",
        ) from exc

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=500,
            detail="A database error occurred while processing the request.",
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your message.",
        ) from exc

    finally:
        db.close()
