# Palm Mind AI Assistant

An AI-powered backend application built with **FastAPI** that combines document ingestion, Retrieval-Augmented Generation (RAG), conversational memory, and intelligent interview scheduling.

## Features

### 1. Document Ingestion
- Upload PDF and TXT documents through a REST API.
- Extract text using PyMuPDF.
- Supports fixed-size and recursive character chunking.
- Generate embeddings using Sentence Transformers (`all-MiniLM-L6-v2`).
- Store document vectors and chunk metadata in Qdrant.
- Store document metadata in PostgreSQL.
- Enforces a 10 MB upload limit.

### 2. Conversational RAG
- Ask questions about uploaded documents.
- Retrieve relevant chunks using Qdrant similarity search.
- Generate context-aware responses using Google Gemini.
- Manually implemented retrieval and prompt construction without `RetrievalQAChain`.
- Returns source information with answers.

### 3. Conversational Memory
- Redis-based session memory.
- Supports multi-turn conversations.
- Maintains separate conversation sessions.
- Stores temporary interview booking information.

### 4. Intelligent Interview Scheduling
- Detects interview booking intent.
- Collects candidate name, email, date, and time.
- Requests missing information through follow-up messages.
- Validates booking details using Pydantic.
- Requests confirmation before saving.
- Stores confirmed bookings in PostgreSQL.
- Uses an idempotency identifier to prevent duplicate bookings when a confirmation is retried.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| LLM | Google Gemini |
| Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | Qdrant |
| Relational Database | PostgreSQL |
| ORM | SQLAlchemy |
| Conversational Memory | Redis |
| Document Processing | PyMuPDF |
| Validation | Pydantic |
| Infrastructure | Docker Compose |
| Testing | Pytest, HTTPX |

## Architecture

```text
                 Client
                   |
                   v
             FastAPI Backend
              /          \
             /            \
     Documents API       Chat API
          |                  |
          v                  v
   Document Processing   Booking Intent
          |              Detection
          v                  |
    Text Extraction          v
          |             Booking Service
          v                  |
       Chunking              v
          |             PostgreSQL
          v
      Embeddings
          |
          v
        Qdrant

Chat API
   |
   +---- Redis (Conversation Memory)
   |
   +---- RAG Service
             |
             +---- Qdrant Retrieval
             |
             +---- Gemini API
```

## Project Structure

```text
Palm Mind Intern/
│
├── app/
│   ├── main.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── database.py
│   │
│   ├── models/
│   │   ├── booking.py
│   │   ├── document.py
│   │   └── __init__.py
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
│   └── tests/
│       ├── test_booking.py
│       ├── test_booking_database.py
│       ├── test_chat.py
│       ├── test_chunking.py
│       ├── test_documents.py
│       ├── test_document_processing.py
│       └── test_embeddings.py
│
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── README.md
├── requirements.txt
└── sample_document.txt
```

## Prerequisites

- Python 3.11 or newer
- Docker Desktop
- Google Gemini API key
- Git (for version control)

## Installation and Setup

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd <repository-folder>
```

### 2. Create a virtual environment

Windows:

```cmd
python -m venv venv
venv\Scripts\activate
```

Linux/macOS:

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a template.

Windows:

```cmd
copy .env.example .env
```

Configure your actual Gemini API key and PostgreSQL password in `.env`.

Important: Never commit `.env` or expose your API keys publicly.

### 5. Start infrastructure services

```bash
docker compose up -d postgres redis qdrant
```

Check service status:

```bash
docker compose ps
```

### 6. Run the FastAPI application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### 7. Run the complete application using Docker

Alternatively, run all four services, including the API:

```bash
docker compose up --build -d
```

View logs:

```bash
docker compose logs -f api
```

Stop the services:

```bash
docker compose down
```

Docker volumes are retained when using the command above. Use `docker compose down -v` only if you intentionally want to delete the persisted database and vector data.

## API Documentation

FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Alternative ReDoc documentation:

```text
http://127.0.0.1:8000/redoc
```

### Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application welcome endpoint |
| GET | `/health` | Application health check |
| POST | `/documents/upload` | Upload and process a document |
| POST | `/chat/` | Conversational RAG and interview scheduling |

### 1. Upload a Document

**Endpoint**

```http
POST /documents/upload
```

**Form fields**

| Field | Type | Description |
|---|---|---|
| `file` | File | PDF or TXT document |
| `chunking_strategy` | String | `fixed` or `recursive` |

The default chunking strategy is `recursive`.

**Example using curl**

```bash
curl -X POST "http://127.0.0.1:8000/documents/upload" \
  -F "file=@sample_document.txt" \
  -F "chunking_strategy=recursive"
```

You can also select fixed-size chunking:

```bash
curl -X POST "http://127.0.0.1:8000/documents/upload" \
  -F "file=@sample_document.txt" \
  -F "chunking_strategy=fixed"
```

### 2. Ask Questions About Documents

**Endpoint**

```http
POST /chat/
```

**Request body**

```json
{
  "message": "What is Palm Mind AI Assistant?",
  "session_id": "palm-test-001"
}
```

**Example using curl**

```bash
curl -X POST "http://127.0.0.1:8000/chat/" \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"What is Palm Mind AI Assistant?\",\"session_id\":\"palm-test-001\"}"
```

The response includes:
- Session ID
- Generated answer
- Retrieved source information

Use the same `session_id` to continue a conversation. If omitted, the API generates a new session ID.

### 3. Interview Scheduling

Interview scheduling is handled through the same `/chat/` endpoint.

Example conversation:

```text
User:
I want to schedule an interview.

Assistant:
Sure! May I have your full name?

User:
John Doe.

Assistant:
What is your email address?

User:
john@example.com

Assistant:
What date and time would you prefer?

User:
January 15, 2027 at 10:30 AM.

Assistant:
Please confirm your interview details.

User:
Yes, confirm.

Assistant:
Your interview has been successfully scheduled.
```

The actual conversation will collect any missing information and validate the details before creating the booking.

## Database and Service Access

| Service | Local URL / Port |
|---|---|
| FastAPI | http://127.0.0.1:8000 |
| Swagger | http://127.0.0.1:8000/docs |
| Qdrant Dashboard | http://localhost:6333/dashboard |
| PostgreSQL | localhost:5433 |
| Redis | localhost:6379 |

### Inspect PostgreSQL

```cmd
docker exec -it palm_mind_postgres psql -U postgres -d palm_mind_db
```

Useful SQL commands:

```sql
\dt

SELECT * FROM documents;

SELECT * FROM interview_bookings;
```

Exit:

```sql
\q
```

### Inspect Redis

```cmd
docker exec -it palm_mind_redis redis-cli
```

Useful commands:

```redis
KEYS *
PING
```

Inspect a conversation:

```redis
LRANGE palm_mind:chat:palm-test-001 0 -1
```

Exit:

```redis
exit
```

### Inspect Qdrant

Open:

```text
http://localhost:6333/dashboard
```

The vector collection is:

```text
palm_mind_documents
```

## Running Tests

Run the complete test suite:

```bash
pytest app/tests -v
```

Run individual test modules:

```bash
pytest app/tests/test_chunking.py -v

pytest app/tests/test_embeddings.py -v

pytest app/tests/test_document_processing.py -v

pytest app/tests/test_booking.py -v

pytest app/tests/test_chat.py -v
```

Some integration tests require the configured database and infrastructure services to be running.

## Environment Variables

| Variable | Purpose |
|---|---|
| `APP_NAME` | Application name |
| `APP_ENV` | Application environment |
| `DEBUG` | Debug mode |
| `GEMINI_API_KEY` | Google Gemini API key |
| `GEMINI_MODEL` | Gemini model name |
| `POSTGRES_USER` | PostgreSQL username |
| `POSTGRES_PASSWORD` | PostgreSQL password |
| `POSTGRES_DB` | Database name |
| `POSTGRES_HOST` | PostgreSQL hostname |
| `POSTGRES_PORT` | PostgreSQL port |
| `REDIS_HOST` | Redis hostname |
| `REDIS_PORT` | Redis port |
| `REDIS_DB` | Redis database number |
| `QDRANT_HOST` | Qdrant hostname |
| `QDRANT_PORT` | Qdrant port |
| `QDRANT_COLLECTION` | Qdrant collection name |
| `EMBEDDING_MODEL` | Sentence Transformer model |
| `EMBEDDING_DIMENSION` | Embedding vector dimension |
| `CHUNK_SIZE` | Chunk size |
| `CHUNK_OVERLAP` | Chunk overlap |
| `TOP_K_RESULTS` | Number of retrieved chunks |

For local development, PostgreSQL uses port `5433`. When the API runs inside Docker Compose, it connects to PostgreSQL using the internal port `5432`.

## Important Notes

- The embedding model is downloaded when it is first initialized and requires internet access on first use.
- PDF text extraction is supported; scanned-document OCR is not currently implemented.
- Gemini API usage requires a valid API key and may be subject to Google's usage limits.
- PostgreSQL, Redis, and Qdrant data are persisted using Docker volumes.
- The application uses environment-based configuration. Keep credentials and secrets out of source control.

## Future Improvements

- OCR support for scanned PDFs.
- Authentication and user-level document access.
- Document deletion API.
- Database migrations managed through Alembic.
- Production deployment and monitoring.
- More comprehensive integration and load testing.

## Author

Developed as part of the **Palm Mind Technology Internship Assignment**.

**Project:** Palm Mind AI Assistant

**Purpose:** AI-powered document understanding, conversational RAG, and intelligent interview scheduling.