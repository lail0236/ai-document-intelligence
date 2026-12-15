# Milestone 9 — Vite proxy connectivity message fix

This replaces `frontend/src/api.ts` so the frontend recognizes Vite's
plain-text proxy 500 response when FastAPI is offline. It displays an
actionable backend-unavailable message while preserving actual JSON
backend error details.

## Apply
Extract this ZIP into the project root and merge the `frontend` folder.
Replace `frontend/src/api.ts`.

## Verify
1. Keep the Vite frontend running.
2. Stop FastAPI with Ctrl+C.
3. Refresh the document library.
4. Confirm the message says the DocuMind backend cannot be reached.
5. Restart FastAPI and confirm the document library loads again.

No backend code, database configuration, `.env`, or stored documents change.
