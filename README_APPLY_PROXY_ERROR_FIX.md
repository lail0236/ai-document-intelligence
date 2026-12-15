# Apply the DocuMind backend-connectivity message fix

IMPORTANT: This ZIP has the correct project-relative folder path:
`frontend/src/api.ts`.

Earlier ZIP packaging accidentally placed the replacement at `src/api.ts`
instead of `frontend/src/api.ts`. That was my mistake; sorry.

## Apply
Extract this ZIP directly into the project root:
`ai-document-intelligence-1`

Allow the `frontend` folder to merge and replace:
`frontend/src/api.ts`

Do not place the file in a root-level `src` folder.

## Verify
Keep Vite running, stop FastAPI, and refresh the document library.
Expected message:
"Cannot reach the DocuMind backend. Make sure the FastAPI server is
running at http://127.0.0.1:8000, then try again."

Then restart FastAPI and refresh again. Your saved documents should load.
