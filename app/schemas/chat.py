from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """Request schema for conversational chat."""

    message: str = Field(
        min_length=1,
        max_length=4000,
        description="User's question or message.",
    )

    session_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Conversation session identifier.",
    )


class ChatSource(BaseModel):
    """Source document information returned by RAG."""

    document_id: str | None = None
    filename: str | None = None
    chunk_index: int | None = None
    score: float | None = None
    text: str | None = None


class ChatResponse(BaseModel):
    """Response schema for conversational chat."""

    session_id: str
    answer: str
    sources: list[ChatSource] = Field(default_factory=list)
