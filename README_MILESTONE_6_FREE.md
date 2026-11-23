# Milestone 6 — Local Embeddings & Semantic Search (Free)

This milestone uses Sentence Transformers and the `sentence-transformers/all-MiniLM-L6-v2` model locally. It does not require an API key, paid service, or API credits. The model downloads the first time it is used; subsequent runs load it from the local cache.

## Install

From the project folder with your virtual environment active:

```powershell
py -m pip install -r requirements.txt
```

## Configuration

Keep your existing `.env` and `DATABASE_URL` unchanged. Remove any `OPENAI_API_KEY` line if you added one. Add/update this line:

```text
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

No API key is required.

## Run

```powershell
py -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

## Generate embeddings for a document

Use `POST /documents/{document_id}/embeddings` with an existing document ID. The first call downloads the model (internet needed once), then embeds the document chunks on your computer and saves the vectors in PostgreSQL.

## Semantic search

Use `POST /search/semantic` with a body like:

```json
{
  "query": "What are the assignment requirements?",
  "document_id": "YOUR_DOCUMENT_ID",
  "top_k": 5
}
```

The endpoint embeds the query locally and ranks saved chunks by cosine similarity.

## Notes

- Model: `sentence-transformers/all-MiniLM-L6-v2`
- Embedding size: 384 dimensions
- Device: CPU, to keep setup compatible without requiring a GPU
- No OpenAI package or API billing is used.
- This ZIP contains only Milestone 6 files. Extract into the existing project root and replace files when prompted. Do not overwrite your `.env` file.
