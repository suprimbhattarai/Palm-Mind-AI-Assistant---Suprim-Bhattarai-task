# Palm Mind AI Assistant

An AI-powered backend application built with **FastAPI** that combines document ingestion, Retrieval-Augmented Generation (RAG), conversational memory, and intelligent interview scheduling.

## Features

### 1. Document Ingestion
- Upload PDF and TXT documents.
- Extract text using PyMuPDF.
- Choose between Fixed-Size and Recursive Character Chunking.
- Generate 384-dimensional embeddings using `all-MiniLM-L6-v2`.
- Store document chunks and vector embeddings in Qdrant.
- Store document metadata in PostgreSQL.
- Enforce a 10 MB upload limit and validate file types.

### 2. Conversational RAG
- Ask questions about uploaded documents.
- Retrieve relevant chunks using Qdrant similarity search.
- Generate context-aware answers using Google Gemini.
- Include conversation history when constructing prompts.
- Return relevant document sources with answers.

### 3. Conversational Memory
- Maintain separate conversation sessions.
- Store chat history in Redis.
- Support multi-turn conversations.
- Automatically expire inactive session data.

### 4. Intelligent Interview Scheduling
- Identify interview booking intent through Gemini.
- Collect candidate name, email, date, and time.
- Ask follow-up questions when information is missing.
- Validate booking information using Pydantic.
- Request confirmation before saving a booking.
- Store confirmed bookings in PostgreSQL.
- Use idempotency protection to prevent duplicate bookings.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| LLM | Google Gemini API |
| Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | Qdrant |
| Relational Database | PostgreSQL |
| ORM | SQLAlchemy |
| Conversational Memory | Redis |
| Document Extraction | PyMuPDF |
| Validation | Pydantic |
| Containerization | Docker, Docker Compose |
| Testing | Pytest, HTTPX |

## Architecture

```text
                    Client
                      |
                      v
                FastAPI Backend
                 /           \
                /             \
       Document API          Chat API
            |                    |
            v                    v
      Text Extraction       Booking Intent
            |                    |
            v                    v
        Chunking           Booking Validation
            |                    |
            v                    v
        Embeddings          PostgreSQL
            |
            v
          Qdrant

Chat API
   |
   +---- Redis (Conversation History)
   |
   +---- Qdrant (Similarity Search)
   |
   +---- Gemini API (Answer Generation)
```

The RAG pipeline is implemented manually: the application retrieves relevant chunks from Qdrant, builds a prompt using the retrieved context and conversation history, and sends it to Gemini. It does not use `RetrievalQAChain`.

## Project Structure

```text
Palm Mind Intern/
│
├── app/
│   ├── core/
│   │   ├── config.py
│   │   └── database.py
│   │
│   ├── models/
│   │   ├── booking.py
│   │   └── document.py
│   │
│   ├── routes/
│   │   ├── chat.py
│   │   └── documents.py
│   │
│   ├── schemas/
│   │   ├── booking.py
│   │   ├── chat.py
│   │   └── document.py
│   │
│   ├── services/
│   │   ├── booking_intent_service.py
│   │   ├── booking_service.py
│   │   ├── chunking.py
│   │   ├── document_service.py
│   │   ├── embedding_service.py
│   │   ├── memory_service.py
│   │   ├── rag_service.py
│   │   ├── text_extractor.py
│   │   └── vector_service.py
│   │
│   ├── tests/
│   │   ├── test_booking.py
│   │   ├── test_booking_database.py
│   │   ├── test_chat.py
│   │   ├── test_chunking.py
│   │   ├── test_documents.py
│   │   ├── test_document_processing.py
│   │   └── test_embeddings.py
│   │
│   └── main.py
│
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.11 or later
- Docker Desktop
- Google Gemini API key

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Palm-Mind-Intern
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```cmd
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a local `.env` file based on `.env.example`.

Configure the following variables:

```env
APP_NAME=Palm Mind AI Assistant
APP_ENV=development
DEBUG=True

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite

POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_DB=palm_mind_db
POSTGRES_HOST=localhost
POSTGRES_PORT=5433

REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

QDRANT_HOST=localhost
QDRANT_PORT=6333
QDRANT_COLLECTION=palm_mind_documents

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DIMENSION=384

CHUNK_SIZE=500
CHUNK_OVERLAP=50
TOP_K_RESULTS=5
```

Never commit `.env` or expose API keys publicly.

### 5. Start infrastructure services

```bash
docker compose up -d postgres redis qdrant
```

### 6. Start the FastAPI application

```bash
uvicorn app.main:app --reload
```

## Running with Docker Compose

To build and start all services:

```bash
docker compose up --build -d
```

Check service status:

```bash
docker compose ps
```

View API logs:

```bash
docker compose logs api --tail 100
```

## API Documentation

Once the application is running, open:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health Check: http://127.0.0.1:8000/health

### 1. Health Check

**GET** `/health`

Checks whether the application is running.

### 2. Upload a Document

**POST** `/documents/upload`

Content type: `multipart/form-data`

Parameters:

| Parameter | Type | Description |
|---|---|---|
| file | File | PDF or TXT document |
| chunking_strategy | String | `fixed` or `recursive` |

Example:

```bash
curl -X POST "http://127.0.0.1:8000/documents/upload" \
  -F "file=@sample_document.txt" \
  -F "chunking_strategy=recursive"
```

Maximum supported upload size: 10 MB.

### 3. Chat and Interview Scheduling

**POST** `/chat/`

Content type: `application/json`

Example request:

```json
{
  "message": "What is the uploaded document about?",
  "session_id": "palm-test-001"
}
```

Example response structure:

```json
{
  "session_id": "palm-test-001",
  "answer": "The document explains ...",
  "sources": []
}
```

Use the same `session_id` to continue a conversation. The `sources` array contains retrieved document source information when applicable.

The same chat endpoint also handles interview scheduling conversations.

## Databases and Monitoring

| Service | Address |
|---|---|
| FastAPI | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| PostgreSQL | localhost:5433 |
| Redis | localhost:6379 |
| Qdrant API | http://localhost:6333 |
| Qdrant Dashboard | http://localhost:6333/dashboard |

PostgreSQL stores document metadata and interview bookings.

Qdrant stores document chunk embeddings and associated payloads.

Redis stores conversation history and temporary interview booking drafts.

## Running Tests

Run the complete test suite:

```bash
pytest -v
```

Run an individual test module:

```bash
pytest app/tests/test_booking.py -v
pytest app/tests/test_documents.py -v
pytest app/tests/test_chat.py -v
```

## Current Limitations

- PDF extraction uses PyMuPDF; scanned PDFs requiring OCR are not supported.
- Document uploads are limited to 10 MB.
- The application requires a valid Google Gemini API key for LLM-powered functionality.
- The embedding model is downloaded when first initialized if it is not already cached.

## Future Improvements

- Add OCR support for scanned documents.
- Add authentication and user-level document access.
- Add document deletion and management endpoints.
- Introduce database migrations into the deployment workflow.
- Add production monitoring and structured observability.

## Author

**Palm Mind Technology Internship Project**

Developed as an AI-powered backend application demonstrating document processing, vector search, conversational RAG, session memory, and intelligent interview scheduling.
