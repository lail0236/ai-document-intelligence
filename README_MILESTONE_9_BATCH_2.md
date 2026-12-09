# Milestone 9 — Batch 2: API integration tests

This batch adds API-level tests using FastAPI TestClient and an isolated in-memory SQLite database. It does not connect to or modify the development PostgreSQL database. Embedding generation is mocked so tests do not download or run a model and do not require any paid service.

## Install

From the project root, with `.venv` activated:

```powershell
py -m pip install -r requirements-dev.txt
```

## Apply

Extract the ZIP into the project root and merge the `tests` folder. Keep existing tests. This batch adds `tests/test_api_integration.py` and updates `requirements-dev.txt` to include `httpx`.

## Run

```powershell
py -m pytest
```

The tests cover health routes, PDF upload validation, persistence and retrieval, chunk endpoints, embedding generation, semantic search, and RAG question answering. All database operations use a temporary in-memory SQLite database; the existing PostgreSQL data is not touched.
