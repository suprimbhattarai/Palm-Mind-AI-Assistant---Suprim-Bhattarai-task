# Palm Mind AI Assistant

An AI-powered document intelligence and conversational assistant developed as part of the **Palm Mind Technology Internship Assignment**.

Palm Mind AI Assistant combines document ingestion, Retrieval-Augmented Generation (RAG), conversational memory, and intelligent interview scheduling into a full-stack application.

The project consists of a **Python FastAPI backend** and a **React frontend**, integrated with Google Gemini, Sentence Transformers, Qdrant, PostgreSQL, and Redis.

The primary objective was to build a functional, modular, and production-oriented AI backend that can process documents, answer questions using their contents, maintain conversational context, and intelligently manage interview bookings.

---

# Table of Contents

- [Project Overview](#project-overview)
- [Assignment Objectives](#assignment-objectives)
- [Application Screenshots](#application-screenshots)
- [Features Implemented](#features-implemented)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [RAG Pipeline](#rag-pipeline)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Database and Storage](#database-and-storage)
- [Testing](#testing)
- [Security and Validation](#security-and-validation)
- [Current Limitations](#current-limitations)
- [Future Improvements](#future-improvements)
- [Author](#author)

---

# Project Overview

Palm Mind AI Assistant is designed to demonstrate how modern AI technologies can be integrated into a practical backend application.

Users can upload PDF and TXT documents, which are processed into smaller chunks and converted into vector embeddings. These embeddings are stored in Qdrant, allowing the application to retrieve relevant information when users ask questions.

Google Gemini generates answers using the retrieved document context and conversation history. Redis maintains session-based conversational memory, while PostgreSQL stores document metadata and interview booking records.

A React frontend provides an interface for interacting with the backend functionalities.

The application includes:

- Document upload and management.
- Two selectable document chunking strategies.
- Semantic search using vector embeddings.
- Context-aware AI conversations.
- Session-based conversational memory.
- AI-powered interview scheduling.
- Interview booking management.
- Dashboard statistics and service status.
- API documentation through Swagger UI.

---

# Assignment Objectives

The internship assignment focused on developing two major REST API functionalities.

## 1. Document Ingestion API

The objective was to develop an API capable of accepting PDF and TXT documents, extracting their text, processing the content, generating embeddings, and storing the resulting vectors.

The implementation includes:

- PDF and TXT file uploads.
- Text extraction using PyMuPDF.
- Fixed-Size Chunking.
- Recursive Character Chunking.
- Embedding generation using Sentence Transformers.
- Qdrant vector storage.
- PostgreSQL document metadata management.
- File validation and upload size restrictions.

## 2. Conversational RAG API

The objective was to build a conversational API that answers questions using previously uploaded documents.

The implementation includes:

- Similarity search through Qdrant.
- Retrieval of relevant document chunks.
- Context-aware prompt construction.
- Google Gemini response generation.
- Conversation history integration.
- Redis-based session memory.
- Multi-turn conversations.

The RAG pipeline was implemented manually without using LangChain's `RetrievalQAChain`.

## 3. Additional Application Functionality

Beyond the core document ingestion and conversational RAG requirements, the application also includes:

- Intelligent interview scheduling through natural language.
- Candidate information extraction and validation.
- Booking confirmation workflow.
- PostgreSQL interview booking management.
- Booking cancellation.
- React-based frontend.
- Dashboard statistics and service connectivity indicators.
- Docker-based infrastructure configuration.

---

# Application Screenshots

The following screenshots demonstrate the implemented frontend features and the underlying database integrations.

## 1. Dashboard

The dashboard provides an overview of the application, including document counts, conversation statistics, interview bookings, and infrastructure service status.

![Dashboard](docs/screenshots/dashboard.png)

## 2. Document Management

Users can upload PDF and TXT documents, select a chunking strategy, monitor processing status, view document metadata, and delete uploaded documents.

![Document Management](docs/screenshots/documents.png)

## 3. AI Chat Assistant

The chat interface allows users to interact with Palm Mind AI Assistant, ask questions, and receive AI-generated responses.

![AI Chat](docs/screenshots/chat.png)

## 4. Retrieval-Augmented Generation

The RAG functionality retrieves relevant document chunks from Qdrant and provides source information alongside the generated response.

![RAG Sources](docs/screenshots/rag-sources.png)

## 5. Intelligent Interview Scheduling

The AI assistant can recognize interview scheduling requests, collect candidate information, ask follow-up questions, and request confirmation before creating a booking.

![Interview Scheduling](docs/screenshots/interview-scheduling.png)

## 6. Interview Booking Management

The bookings page displays stored interview appointments and provides the ability to cancel bookings.

![Interview Bookings](docs/screenshots/bookings.png)

## 7. FastAPI Swagger Documentation

Swagger UI provides interactive documentation for testing and exploring the backend REST API endpoints.

![Swagger API Documentation](docs/screenshots/swagger.png)

---

# Database and Infrastructure Screenshots

The following screenshots demonstrate that application data is stored in the corresponding infrastructure services.

## 1. PostgreSQL – Document Records

PostgreSQL stores document metadata, including document IDs, filenames, file types, file sizes, processing statuses, chunk counts, and timestamps.

![PostgreSQL Document Records](docs/screenshots/postgres-documents.png)

## 2. PostgreSQL – Interview Bookings

Confirmed interview bookings are stored in PostgreSQL, including candidate details, interview date and time, booking status, and timestamps.

![PostgreSQL Interview Bookings](docs/screenshots/postgres-bookings.png)

## 3. Redis – Conversation History

Redis maintains session-based conversation history, allowing the assistant to preserve context across multiple messages.

![Redis Conversation History](docs/screenshots/redis-chat-history.png)

## 4. Redis – Interview Booking Draft

Redis temporarily stores incomplete interview booking information while the assistant collects the required candidate details.

![Redis Booking Draft](docs/screenshots/redis-booking-draft.png)

## 5. Qdrant – Vector Storage

Qdrant stores document chunk embeddings and associated payload information used for semantic similarity search.

![Qdrant Vector Database](docs/screenshots/qdrant.png)

---

# Features Implemented

## 1. Document Ingestion and Management

- Upload PDF and TXT documents.
- Extract PDF text using PyMuPDF.
- Support Fixed-Size and Recursive Character Chunking.
- Generate 384-dimensional embeddings.
- Use the `all-MiniLM-L6-v2` Sentence Transformers model.
- Store document chunks and embeddings in Qdrant.
- Store document metadata in PostgreSQL using SQLAlchemy.
- Track document processing status and chunk counts.
- Validate file types and enforce a 10 MB upload limit.
- List and delete uploaded documents.
- Handle processing failures and update document status.

## 2. Conversational RAG

- Accept natural-language questions through the chat API.
- Convert questions into embeddings.
- Retrieve relevant document chunks using Qdrant similarity search.
- Combine retrieved context with the user's question.
- Include previous conversation messages in prompt construction.
- Generate context-aware answers through Google Gemini.
- Return relevant document sources with responses.
- Implement retrieval and prompt construction manually.

## 3. Conversational Memory

- Maintain separate conversation sessions.
- Store chat history in Redis.
- Retrieve previous conversation messages.
- Support multi-turn conversations.
- Automatically expire inactive session data using Redis TTL.
- Maintain temporary interview booking drafts.

## 4. Intelligent Interview Scheduling

- Detect interview scheduling intent using Google Gemini.
- Extract candidate information from natural-language messages.
- Collect candidate name, email, interview date, and time.
- Ask follow-up questions for missing information.
- Validate extracted information using Pydantic.
- Validate email and interview date/time.
- Request explicit confirmation before saving bookings.
- Store confirmed bookings in PostgreSQL.
- Implement idempotency protection against duplicate bookings.
- Retrieve existing bookings.
- Cancel bookings while preserving their database records.

## 5. Dashboard

- Display uploaded document statistics.
- Display conversation counts.
- Display interview booking statistics.
- Show infrastructure connectivity information.
- Retrieve statistics from the backend dashboard API.

## 6. Frontend Application

The frontend was developed using React and Vite.

It includes four main pages:

| Page | Functionality |
|---|---|
| Dashboard | Application statistics and service status |
| Documents | Document uploading, listing, and deletion |
| Chat | Conversational RAG and interview scheduling |
| Bookings | Interview booking listing and cancellation |

Additional frontend functionality includes:

- Axios-based API communication.
- Markdown rendering for AI responses.
- Display of retrieved document sources.
- Loading and error states.
- Conversation session persistence in browser local storage.
- Copy and regenerate response controls.
- Responsive chat interface.

---

# Technology Stack

| Component | Technology |
|---|---|
| Backend Language | Python 3.11+ |
| Backend Framework | FastAPI |
| Frontend | React |
| Frontend Build Tool | Vite |
| Programming Language | JavaScript |
| LLM | Google Gemini API |
| Embedding Framework | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | Qdrant |
| Relational Database | PostgreSQL |
| ORM | SQLAlchemy |
| Conversational Memory | Redis |
| Document Extraction | PyMuPDF |
| Data Validation | Pydantic |
| Frontend HTTP Client | Axios |
| Markdown Rendering | React Markdown |
| Containerization | Docker |
| Container Orchestration | Docker Compose |
| Testing | Pytest, HTTPX |

---

# System Architecture

```text
                       USER
                         |
                         v
                  REACT FRONTEND
                         |
                         v
                  FASTAPI BACKEND
                         |
          +--------------+--------------+
          |              |              |
          v              v              v
     DOCUMENT API     CHAT API      BOOKINGS API
          |              |              |
          v              |              |
    TEXT EXTRACTION      |              |
          |              |              |
          v              |              |
       CHUNKING           |              |
          |              |              |
          v              |              |
      EMBEDDINGS          |              |
          |              |              |
          v              v              v
       QDRANT          RAG SERVICE    POSTGRESQL
          |              |
          |        +-----+------+
          |        |            |
          v        v            v
     VECTOR      REDIS        GEMINI
     SEARCH      MEMORY        API
                    |
                    v
             CHAT HISTORY
             BOOKING DRAFTS
```

### Storage Responsibilities

| Service | Responsibility |
|---|---|
| PostgreSQL | Document metadata and interview bookings |
| Qdrant | Document chunk embeddings and vector payloads |
| Redis | Conversation history and temporary booking drafts |
| Gemini | Natural-language understanding and answer generation |
| Sentence Transformers | Text and query embedding generation |

---

# RAG Pipeline

The application implements a custom Retrieval-Augmented Generation pipeline.

The retrieval and generation workflow is:

1. The user sends a question through the React chat interface.
2. FastAPI receives the request.
3. The backend retrieves the conversation history from Redis.
4. Sentence Transformers converts the question into a vector embedding.
5. Qdrant performs similarity search against stored document embeddings.
6. The backend retrieves the most relevant document chunks.
7. The retrieved context, conversation history, and user question are combined into a prompt.
8. Google Gemini generates a response using the provided context.
9. The user message and assistant response are stored in Redis.
10. FastAPI returns the answer and retrieved document sources to the frontend.

The RAG workflow is implemented manually without using `RetrievalQAChain`.

---

# Project Structure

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
│   │   ├── bookings.py
│   │   ├── chat.py
│   │   ├── dashboard.py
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
├── frontend/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   └── ui/
│   │   ├── hooks/
│   │   ├── pages/
│   │   │   ├── Bookings.jsx
│   │   │   ├── Chat.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   └── Documents.jsx
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── index.css
│   │
│   ├── package.json
│   └── vite.config.js
│
├── docs/
│   └── screenshots/
│       ├── bookings.png
│       ├── chat.png
│       ├── dashboard.png
│       ├── documents.png
│       ├── interview-scheduling.png
│       ├── postgres-bookings.png
│       ├── postgres-documents.png
│       ├── qdrant.png
│       ├── rag-sources.png
│       ├── redis-booking-draft.png
│       ├── redis-chat-history.png
│       └── swagger.png
│
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

# Installation and Setup

## Prerequisites

Install the following before running the project:

- Python 3.11 or later.
- Node.js and npm.
- Docker Desktop.
- Git.
- Google Gemini API key.

## 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Palm-Mind-Intern
```

## 2. Create a Python Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```cmd
venv\Scripts\activate
```

## 3. Install Backend Dependencies

From the project root:

```bash
pip install -r requirements.txt
```

## 4. Install Frontend Dependencies

Navigate to the frontend directory:

```bash
cd frontend
```

Install the Node.js packages:

```bash
npm install
```

Return to the project root:

```bash
cd ..
```

## 5. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure the required variables according to your `app/core/config.py` implementation.

Example:

```env
APP_NAME=Palm Mind AI Assistant
APP_ENV=development
DEBUG=True

GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_configured_gemini_model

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

**Important:** The variable names and values must match the actual configuration used by the application. Never commit your `.env` file or publish API keys.

## 6. Start Infrastructure Services

Make sure Docker Desktop is running.

From the project root:

```bash
docker compose up -d postgres redis qdrant
```

Check the running containers:

```bash
docker compose ps
```

---

# Running the Application

The backend and frontend run separately during local development.

## 1. Start the Backend

Open a terminal in the project root and activate the virtual environment:

```cmd
venv\Scripts\activate
```

Start FastAPI:

```bash
uvicorn app.main:app --reload
```

Backend:

http://127.0.0.1:8000

Swagger documentation:

http://127.0.0.1:8000/docs

## 2. Start the Frontend

Open a second terminal:

```cmd
cd frontend
npm run dev
```

Open the frontend address displayed by Vite, usually:

http://localhost:5173

## 3. Run the Complete Application with Docker Compose

To build and start the configured Docker services:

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

Stop the services:

```bash
docker compose down
```

---

# API Documentation

FastAPI provides interactive API documentation.

| Documentation | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| Health Check | http://127.0.0.1:8000/health |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check backend health |
| GET | `/dashboard/stats` | Retrieve dashboard statistics |
| POST | `/documents/upload` | Upload and process a document |
| GET | `/documents/` | Retrieve uploaded documents |
| DELETE | `/documents/{document_id}` | Delete a document |
| POST | `/chat/` | Send a chat message or schedule an interview |
| GET | `/bookings/` | Retrieve interview bookings |
| PATCH | `/bookings/{booking_id}/cancel` | Cancel an interview booking |

## 1. Health Check

**GET** `/health`

Checks whether the FastAPI application is running.

## 2. Upload a Document

**POST** `/documents/upload`

Content type: `multipart/form-data`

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

Maximum upload size: 10 MB.

## 3. Chat and Interview Scheduling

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

Use the same `session_id` to continue a conversation.

The `sources` array contains retrieved document source information when applicable.

The same endpoint also handles interview scheduling conversations.

## 4. Retrieve Interview Bookings

**GET** `/bookings/`

Returns stored interview booking records.

## 5. Cancel an Interview Booking

**PATCH** `/bookings/{booking_id}/cancel`

Changes the booking status to `cancelled` while preserving the booking record.

---

# Database and Infrastructure

| Service | Address |
|---|---|
| FastAPI | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| PostgreSQL | localhost:5433 |
| Redis | localhost:6379 |
| Qdrant API | http://localhost:6333 |
| Qdrant Dashboard | http://localhost:6333/dashboard |

## PostgreSQL

PostgreSQL is used as the relational database.

It stores:

- Document metadata.
- Document processing status.
- File information and chunk counts.
- Candidate names and email addresses.
- Interview dates and times.
- Booking status and timestamps.

SQLAlchemy is used for database interaction and ORM model management.

## Redis

Redis provides session-based conversational memory.

It stores:

- User chat messages.
- Assistant responses.
- Conversation session history.
- Temporary interview booking drafts.

Redis TTL is used to expire inactive session data.

## Qdrant

Qdrant is used as the vector database.

It stores:

- Document chunk embeddings.
- Document identifiers.
- Filenames.
- Chunk metadata.
- Payload information used during similarity search.

---

# Testing

The project includes automated tests using Pytest and HTTPX.

Run the complete test suite:

```bash
pytest -v
```

Run individual test modules:

```bash
pytest app/tests/test_booking.py -v
pytest app/tests/test_booking_database.py -v
pytest app/tests/test_chat.py -v
pytest app/tests/test_chunking.py -v
pytest app/tests/test_documents.py -v
pytest app/tests/test_document_processing.py -v
pytest app/tests/test_embeddings.py -v
```

---

# Security and Validation

The application includes several validation and reliability measures:

- PDF and TXT file type validation.
- Maximum document upload size of 10 MB.
- Safe handling of uploaded filenames.
- Pydantic validation for booking information.
- Email and interview date/time validation.
- Explicit confirmation before creating bookings.
- Idempotency protection for booking creation.
- Environment-based configuration for sensitive credentials.
- Redis expiration for temporary session data.
- Database transaction handling and document processing error states.

---

# Current Limitations

- Scanned PDFs requiring OCR are not supported.
- Document uploads are limited to 10 MB.
- A valid Google Gemini API key is required for LLM-powered features.
- The embedding model must be downloaded or available in the local cache.
- User authentication and role-based access control are not currently implemented.

---

# Future Improvements

- Add OCR support for scanned PDF documents.
- Implement authentication and authorization.
- Add user-level document and conversation isolation.
- Introduce Alembic database migrations.
- Improve production logging and monitoring.
- Add deployment automation.
- Improve scalability and background document processing.

---

# Author

**Palm Mind Technology Internship Project**

**Project:** Palm Mind AI Assistant

Developed as a full-stack AI application demonstrating document ingestion, embedding generation, vector search, Retrieval-Augmented Generation, conversational memory, and intelligent interview scheduling.

The project demonstrates practical integration of modern AI technologies with backend development, database management, API design, and frontend development.