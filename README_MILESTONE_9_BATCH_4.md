# Milestone 9 — Batch 4: Frontend reliability

This update improves frontend error handling while preserving the existing DocuMind layout.

## Changes
- Clearer client-side PDF checks for extension, empty files, size, and MIME type.
- Distinguishes a successful document upload from a failed embedding-generation step.
- Converts backend connectivity failures into actionable messages.
- Improves parsing of FastAPI validation/error responses.
- Displays an explicit no-reliable-answer state and handles missing source passages.
- Uses alert semantics for errors and improves the refresh button's accessible label/state.

## Apply
Extract the ZIP into the project root and merge the `frontend` folder.
Replace the files under `frontend/src` when prompted.

No backend files, database settings, `.env` files, or stored documents are changed.

## Verify
From the `frontend` directory run:

    npm run build

Then start the backend and frontend as usual and manually check:
1. Upload a non-PDF file.
2. Upload a zero-byte file.
3. Stop the backend and refresh the library.
4. Ask a question that has no answer in the selected document.
5. Upload a valid PDF and confirm the success message appears after indexing.
