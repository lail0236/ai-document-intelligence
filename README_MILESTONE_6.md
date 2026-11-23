# Milestone 6 — Embeddings & Semantic Search

This milestone adds OpenAI embeddings for saved document chunks and semantic search over those embeddings.

## 1. Install the new dependency

With your virtual environment activated:

```powershell
py -m pip install -r requirements.txt
```

## 2. Configure your API key

Copy `.env.example` to `.env` if you do not already have a `.env` file. Keep your existing `DATABASE_URL` value if it is already configured for port 5434. Add your key:

```text
OPENAI_API_KEY=your_real_key_here
EMBEDDING_MODEL=text-embedding-3-small
```

Do not commit `.env` or share your API key.

## 3. Start the API

```powershell
py -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs

## 4. Generate embeddings for an existing document

Use Swagger:

`POST /documents/{document_id}/embeddings`

Use your existing document ID. This embeds every stored chunk and saves the vectors in PostgreSQL.

## 5. Try semantic search

Use:

`POST /search/semantic`

Example request body:

```json
{
  "query": "What are the assignment requirements?",
  "document_id": "YOUR_DOCUMENT_ID",
  "top_k": 5
}
```

You can omit `document_id` to search across all documents that have embeddings.

## What this milestone adds

- Embeddings generated from document chunks using `text-embedding-3-small`
- Embeddings persisted in PostgreSQL
- Semantic search by meaning, not just exact keywords
- Similarity scores returned with matching chunks
- Existing document upload, chunking, and retrieval endpoints remain available

This implementation stores vectors as JSON in PostgreSQL and calculates cosine similarity in Python. It is intentionally simple for the current project scale; a later optimization could use PostgreSQL `pgvector` for database-native vector search.
