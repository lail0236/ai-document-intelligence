# DocuMind proxy connectivity message fix

Apply this ZIP by extracting it directly into the repository root
(`ai-document-intelligence-1`). The included path is
`frontend/src/api.ts`.

This recognizes Vite's plain-text HTTP 500 response when its configured
FastAPI upstream is unavailable. Normal JSON FastAPI error responses retain
their actual error details.

After extraction:
1. Keep Vite running (restart it if needed).
2. Stop FastAPI and refresh the document library.
3. Confirm the message says the DocuMind backend cannot be reached.
4. Restart FastAPI and refresh again.

Only `frontend/src/api.ts` is changed. No backend, database, environment,
or stored-document files are included.
