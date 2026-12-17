from fastapi import FastAPI

from app.core.config import settings
from app.core.database import Base, engine
from app.routes.documents import router as documents_router
from app.routes.chat import router as chat_router
from app.models import Document, InterviewBooking
from fastapi.middleware.cors import CORSMiddleware
from app.routes.dashboard import router as dashboard_router
from app.routes.bookings import router as bookings_router

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered document assistant with conversational RAG and interview scheduling.",
    version="1.0.0",
    debug=settings.DEBUG,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(dashboard_router)
app.include_router(bookings_router)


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
