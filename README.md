# DocuMind

DocuMind is a document intelligence application that lets users upload PDF documents, extract and clean their text, generate semantic embeddings locally, and ask questions grounded in the uploaded content.

The project uses a retrieval-augmented question-answering workflow. It retrieves relevant passages from indexed documents and constructs answers from source text, with supporting passages shown so users can verify the results. It does not rely on paid AI APIs or hosted LLM services.

## Screenshots

### Main Interface

![DocuMind Main Interface](screenshots/main-interface.png)

### Document Question Answering

![DocuMind Question Answering](screenshots/question-answering.png)

## Key Highlights

- End-to-end PDF processing and document indexing.
- Locally generated semantic embeddings using Sentence Transformers.
- Semantic retrieval and extractive, source-grounded question answering.
- PostgreSQL persistence for documents, chunks, and embeddings.
- React and TypeScript frontend integrated with a FastAPI backend.
- Dockerized deployment with persistent database and model-cache volumes.
- Automated backend testing and GitHub Actions CI.

## Features

- PDF upload with file validation and a 10 MB size limit.
- PDF text extraction using PyMuPDF.
- Text cleaning and normalization.
- Paragraph-aware document chunking with configurable chunk size and overlap.
- Local semantic embeddings using `sentence-transformers/all-MiniLM-L6-v2`.
- PostgreSQL persistence for documents, chunks, and embeddings.
- Semantic search across indexed document passages.
- Extractive, document-grounded Q&A with supporting source passages and relevance scores.
- Document library and document deletion, including associated chunk and embedding cleanup.
- Frontend handling for upload, indexing, API, and no-answer states.
- Automated backend unit and API integration tests.
- GitHub Actions CI for backend tests and frontend production builds.
- Docker deployment for the database, API, and production frontend.

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy |
| Database | PostgreSQL 16, psycopg |
| PDF processing | PyMuPDF |
| Embeddings | Sentence Transformers, all-MiniLM-L6-v2 |
| Retrieval | Semantic similarity and cosine scoring |
| Frontend | React, TypeScript, Vite |
| Production frontend | Nginx |
| Containers | Docker, Docker Compose |
| Testing and CI | pytest, httpx, GitHub Actions |

## Architecture

1. A user uploads a PDF through the React interface.
2. The FastAPI backend validates the file and extracts its text.
3. The extracted text is cleaned and stored in PostgreSQL.
4. The document is split into overlapping, paragraph-aware chunks.
5. A local Sentence Transformers model generates an embedding for each chunk.
6. A user submits a question. DocuMind embeds the query and retrieves relevant document chunks.
7. The application assembles an extractive answer from retrieved source sentences and displays supporting passages.

**Answering approach:** DocuMind is extractive rather than generative. It does not ask a hosted LLM to invent or compose an answer. When the retrieved passages are not sufficiently relevant, it returns a no-answer response.

## Run Locally

### Prerequisites

- Python 3.12 or compatible
- Node.js 22 or compatible
- Docker Desktop with Docker Compose
- PostgreSQL 16 (the included Compose configuration can run the database)

### 1. Start PostgreSQL

From the repository root:

```powershell
docker compose up -d db
```

The database is exposed locally on port `5434`.

### 2. Configure the Backend

Create or update `.env` in the repository root with the local database connection:

```env
DATABASE_URL=postgresql+psycopg://docintel:docintel_password@127.0.0.1:5434/document_intelligence
```

Do not commit `.env` or credentials.

Create and activate a virtual environment, then install dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

Start FastAPI:

```powershell
py -m uvicorn app.main:app --reload
```

The API runs at `http://127.0.0.1:8000`.

### 3. Start the Frontend

In a separate terminal:

```powershell
cd frontend
npm ci
npm run dev
```

Open the Vite URL shown in the terminal (normally `http://127.0.0.1:5173`).

## Run with Docker Compose

Docker Compose starts the complete production-style stack:

- PostgreSQL database
- FastAPI backend
- React production build served by Nginx

From the repository root:

```powershell
docker compose up --build -d
```

Open the application at:

**http://localhost:8081**

Service ports:

| Service | Host port | Container port |
|---|---:|---:|
| Frontend (Nginx) | 8081 | 80 |
| FastAPI | 8000 | 8000 |
| PostgreSQL | 5434 | 5432 |

The frontend uses Nginx to proxy API requests to the backend. Docker Compose uses persistent named volumes for PostgreSQL data and the local embedding-model cache.

To inspect service status:

```powershell
docker compose ps
```

To view logs:

```powershell
docker compose logs -f
```

To stop the services without deleting persistent data:

```powershell
docker compose down
```

**Data safety:** Do not use `docker compose down -v` unless you intentionally want to remove the named volumes and their stored data.

## Tests and Production Build

Run backend tests from the repository root:

```powershell
py -m pytest -q
```

Build the frontend:

```powershell
cd frontend
npm run build
```

GitHub Actions runs the backend test suite and frontend production build on pushes to `main` and pull requests.

## API Overview

The backend provides endpoints for the main document workflow, including:

| Endpoint | Purpose |
|---|---|
| `GET /health` | Health check |
| `POST /documents/upload` | Upload and process a PDF |
| `GET /documents/` | List stored documents |
| `GET /documents/{document_id}` | Retrieve a document |
| `DELETE /documents/{document_id}` | Delete a document and its related records |
| `GET /documents/{document_id}/chunks` | List document chunks |
| `POST /documents/{document_id}/chunks/generate` | Generate document chunks |
| `POST /documents/{document_id}/embeddings` | Generate or refresh chunk embeddings |
| `POST /search/semantic` | Search indexed content semantically |
| `POST /qa/ask` | Ask a question against indexed documents |

Interactive API documentation is available at `http://localhost:8000/docs` when the backend is running.

## Project Notes

- Embeddings are generated locally with Sentence Transformers.
- No paid AI API key is required.
- Q&A responses are grounded in retrieved source passages; retrieval quality depends on the document content and wording of the question.
- The application is designed as a portfolio project demonstrating document processing, backend API development, relational persistence, semantic retrieval, frontend integration, automated testing, CI, and containerized deployment.
- The application is currently demonstrated through local Docker deployment; no public hosted instance is provided.