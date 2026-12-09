# Milestone 7 — Local Retrieval-Augmented Question Answering

## What this milestone adds
- `POST /qa/ask` accepts a question and optional document ID.
- It embeds the question using the existing local Sentence Transformers model.
- It retrieves the most relevant saved document chunks using cosine similarity.
- It assembles an answer from relevant sentences in those chunks.
- It returns source filenames, chunk IDs, similarity scores, and excerpts.

## Important design choice: fully free and local
This version uses **extractive RAG**. It selects relevant sentences verbatim from retrieved passages rather than calling a paid or remote generative model. This keeps the project free of API charges and makes every answer traceable to its source. It is a practical first RAG implementation; a local generative model can be considered as a later enhancement if the machine can run one comfortably.

## Requirements
No new packages are required. It uses the local embedding model and database already installed in Milestone 6.

## Run
```powershell
py -m uvicorn app.main:app --reload
```

Open:
`http://127.0.0.1:8000/docs`

## Test
Use `POST /qa/ask` with:

```json
{
  "query": "What are the assignment requirements?",
  "document_id": "8a5aa7d8-ebda-419e-8a5d-e85b3b1c8beb",
  "top_k": 5
}
```

The document must already have chunks and embeddings. The response contains an answer assembled from relevant sentences and source excerpts.

## Notes
- No API key is required.
- No paid service is used.
- The first use of the local embedding model may require an internet connection if the model is not already cached.
- The answer is extractive, not a free-form generated response. Check the returned sources to verify the passages.
