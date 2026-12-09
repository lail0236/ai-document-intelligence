# Milestone 7 — Answer Quality Improvements

This patch improves the existing fully local, extractive RAG answer assembly.

## Improvements
- Keeps consecutive numbered or bulleted items together as a complete list.
- Recognizes common word forms such as "submitted", "submission", and "files".
- Scores answer candidates using both semantic relevance and direct question-term overlap.
- Downranks unrelated due-date metadata when the question is not about deadlines.
- Retains the existing source metadata and source excerpts in the API response.

## Install
Extract this ZIP into the project root and replace files when prompted.
Only `app/services/qa_service.py` is replaced. No dependency installation, database migration, or `.env` change is required.

## Test
Restart the API and call `POST /qa/ask` with:

```json
{
  "query": "What files must be submitted for the assignment?",
  "document_id": "8a5aa7d8-ebda-419e-8a5d-e85b3b1c8beb",
  "top_k": 5
}
```

Expected answer should preserve all three numbered submission items:
1. ARMv8 code file (.s)
2. read me file (.txt)
3. report (.docx or .pdf)

Source excerpts should still identify the originating document and chunk.
