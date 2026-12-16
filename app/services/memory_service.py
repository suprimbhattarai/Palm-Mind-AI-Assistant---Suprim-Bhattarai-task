import json
from functools import lru_cache

from redis import Redis

from app.core.config import settings

MAX_HISTORY_MESSAGES = 20

SESSION_TTL_SECONDS = 86400


@lru_cache(maxsize=1)
def get_redis_client() -> Redis:
    """Create and reuse a Redis connection."""

    return Redis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
    )


def get_session_key(session_id: str) -> str:
    """Generate a Redis key for a conversation."""

    if not session_id or not session_id.strip():
        raise ValueError("Session ID cannot be empty.")

    return f"palm_mind:chat:{session_id}"


def get_conversation_history(
    session_id: str,
) -> list[dict[str, str]]:
    """Retrieve previous conversation messages from Redis."""

    redis_client = get_redis_client()
    session_key = get_session_key(session_id)

    stored_messages = redis_client.lrange(
        session_key,
        0,
        -1,
    )

    history = []

    for message in stored_messages:
        parsed_message = json.loads(message)

        history.append(
            {
                "role": parsed_message["role"],
                "content": parsed_message["content"],
            }
        )

    return history


def save_message(
    session_id: str,
    role: str,
    content: str,
) -> None:
    """Save a user or assistant message to Redis."""

    if role not in {"user", "assistant"}:
        raise ValueError("Role must be 'user' or 'assistant'.")

    if not content or not content.strip():
        raise ValueError("Message content cannot be empty.")

    redis_client = get_redis_client()
    session_key = get_session_key(session_id)

    message = {
        "role": role,
        "content": content.strip(),
    }

    with redis_client.pipeline(transaction=True) as pipe:
        pipe.rpush(session_key, json.dumps(message))
        pipe.ltrim(
            session_key,
            -MAX_HISTORY_MESSAGES,
            -1,
        )
        pipe.expire(
            session_key,
            SESSION_TTL_SECONDS,
        )
        pipe.execute()


def clear_conversation_history(session_id: str) -> None:
    """Delete a conversation session from Redis."""

    redis_client = get_redis_client()
    session_key = get_session_key(session_id)

    redis_client.delete(session_key)


def get_booking_draft(session_id: str) -> dict | None:
    """Retrieve an incomplete booking draft from Redis."""

    redis_client = get_redis_client()
    draft_key = f"palm_mind:booking:{session_id}"

    stored_draft = redis_client.get(draft_key)

    if stored_draft is None:
        return None

    return json.loads(stored_draft)


def save_booking_draft(session_id: str, draft: dict) -> None:
    """Save or update a booking draft in Redis."""

    if not session_id or not session_id.strip():
        raise ValueError("Session ID cannot be empty.")

    redis_client = get_redis_client()
    draft_key = f"palm_mind:booking:{session_id}"

    redis_client.setex(
        draft_key,
        SESSION_TTL_SECONDS,
        json.dumps(draft),
    )


def clear_booking_draft(session_id: str) -> None:
    """Delete a booking draft from Redis."""

    if not session_id or not session_id.strip():
        raise ValueError("Session ID cannot be empty.")

    redis_client = get_redis_client()
    draft_key = f"palm_mind:booking:{session_id}"

    redis_client.delete(draft_key)
