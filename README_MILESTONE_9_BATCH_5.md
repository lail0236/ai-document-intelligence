# DocuMind — Milestone 9, Batch 5: Document deletion

Extract this ZIP into the repository root (`ai-document-intelligence-1`) and
allow it to overwrite the included files.

## What changed

- Adds `DELETE /documents/{document_id}`.
- Explicitly removes a document's embeddings and chunks before deleting the
  document, within one database transaction.
- Returns `404` when the requested document does not exist.
- Adds a delete control beside each item in the React document library, with
  a confirmation prompt and clear success/error feedback.
- Clears the displayed answer when its selected document is deleted and
  refreshes the library selection.

## Files included

- `app/api/documents.py`
- `tests/test_api_integration.py`
- `frontend/src/api.ts`
- `frontend/src/App.tsx`
- `frontend/src/styles.css`

## Verify

Backend, from the repository root with the virtual environment active:

```powershell
py -m pytest -q
```

Frontend:

```powershell
cd frontend
npm run build
```

The two new API integration tests verify successful deletion (including
dependent chunks and embeddings) and the `404` response for a missing document.

No environment files, database files, uploaded documents, dependencies,
or generated build output are included.
