from fastapi import FastAPI

from app.core.config import settings
from app.core.database import Base, engine

from app.models import Document, InterviewBooking

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered document assistant with conversational RAG and interview scheduling.",
    version="1.0.0",
    debug=settings.DEBUG,
)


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
