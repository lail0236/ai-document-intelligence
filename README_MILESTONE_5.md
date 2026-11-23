# Milestone 5 — Document Chunking

## What changed
- Added paragraph-aware chunking with sentence/word boundary fallbacks.
- Added overlap between adjacent chunks to preserve context.
- Added a PostgreSQL `document_chunks` table.
- New PDF uploads automatically create chunks.
- Added API endpoints to retrieve and regenerate chunks.

## Defaults
- Chunk size: 1,000 characters
- Overlap: 150 characters
- Chunk indices begin at 0.
- Chunking is character-based (not token-based) for this milestone.

## API endpoints
- `POST /documents/upload` — uploads, extracts, cleans, saves, and chunks a PDF.
- `GET /documents/{document_id}/chunks` — retrieves chunks in order.
- `POST /documents/{document_id}/chunks/generate?chunk_size=1000&overlap=150` — generates/re-generates chunks for an existing document.
- Existing list/detail endpoints remain unchanged.

## Existing documents
Previously uploaded documents are not automatically chunked. Generate chunks for an existing document using the POST generation endpoint.

## Run
```powershell
py -m uvicorn app.main:app --reload
```

Swagger:
http://127.0.0.1:8000/docs

## Test the existing PDF
1. Expand `POST /documents/{document_id}/chunks/generate`.
2. Enter the existing document ID.
3. Leave `chunk_size` at 1000 and `overlap` at 150.
4. Execute.
5. Call `GET /documents/{document_id}/chunks` to retrieve the chunks.

## Notes
This is an initial chunking strategy. Later milestones can improve it with token-aware chunk sizes and structure-aware chunking (such as headings and sections).
