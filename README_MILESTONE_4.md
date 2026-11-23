# Milestone 4: Persistent Document Storage

This milestone adds PostgreSQL persistence to the API.

## What it adds

- PostgreSQL database via Docker Compose
- SQLAlchemy ORM
- Database session dependency
- Document database model
- Upload now saves document metadata and extracted text
- `GET /documents/` lists saved documents
- `GET /documents/{document_id}` retrieves a saved document and its text

## Setup

1. Copy `.env.example` to `.env` in the project root.
2. Make sure Docker Desktop is installed and running.
3. Start PostgreSQL:

```powershell
docker compose up -d
```

4. Activate the project virtual environment.
5. Install updated dependencies:

```powershell
py -m pip install -r requirements.txt
```

6. Run the API:

```powershell
py -m uvicorn app.main:app --reload
```

The application creates the initial database table automatically at startup.

## Test in Swagger

Open http://127.0.0.1:8000/docs

1. Upload a PDF using `POST /documents/upload`.
2. List saved documents using `GET /documents/`.
3. Copy a document ID from the list.
4. Retrieve that document using `GET /documents/{document_id}`.

## Important

Uploaded PDF files themselves are not stored in this milestone. The database stores metadata and extracted raw/cleaned text. The original PDF file storage feature can be added later.

The database is persisted in a Docker volume named `postgres_data`. Stopping the container does not delete the data. Do not use `docker compose down -v` unless you intentionally want to delete the database volume.
