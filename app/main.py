from fastapi import FastAPI

from app.core.config import settings
from app.core.database import Base, engine
from app.routes.documents import router as documents_router
from app.routes.chat import router as chat_router
from app.models import Document, InterviewBooking

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered document assistant with conversational RAG and interview scheduling.",
    version="1.0.0",
    debug=settings.DEBUG,
)

app.include_router(documents_router)
app.include_router(chat_router)


@app.get("/", tags=["Health"])
def root():
    return {
        "message": "Welcome to Palm Mind AI Assistant!",
        "status": "running",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "application": settings.APP_NAME,
    }
