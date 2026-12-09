# Milestone 8 — React Frontend

## Overview
This milestone adds a React + TypeScript + Vite frontend for the existing FastAPI backend.

Features:
- Upload PDF files (maximum 10 MB).
- Automatically generate local embeddings after upload.
- Browse and select saved documents.
- Ask questions about the selected document.
- View extractive answers and expandable source passages.
- Responsive desktop and mobile layout.

## No paid services
The frontend uses React, Vite, TypeScript, and Lucide icons. It does not call paid AI services. Fonts are loaded from Google Fonts when internet access is available; the app still works if the font request is unavailable, using local fallback fonts.

## Install
1. Extract the ZIP into the project root.
2. It creates a `frontend` folder.
3. Open a NEW VS Code terminal in the frontend folder:
   ```powershell
   cd frontend
   npm install
   npm run dev
   ```
4. Keep the FastAPI backend running in another terminal:
   ```powershell
   py -m uvicorn app.main:app --reload
   ```
5. Open `http://127.0.0.1:5173`.

## API connection
Vite proxies `/api/*` requests to `http://127.0.0.1:8000/*`. No FastAPI CORS configuration change is needed for local development.

## Upload flow
The existing backend creates chunks automatically when a document is uploaded. The frontend then calls the existing embeddings endpoint to create local embeddings, so the new document is ready for question answering.

## Notes
- The UI expects the existing endpoints from Milestones 4–7:
  - `GET /documents/`
  - `POST /documents/upload`
  - `POST /documents/{document_id}/embeddings`
  - `POST /qa/ask`
- This milestone does not modify the backend or database.
