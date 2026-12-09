# Milestone 9 — Automated Service Tests

This batch adds isolated unit tests for PDF extraction, text cleaning, chunking,
extractive RAG answer construction, and embedding utility functions.

## Install test dependency

From the project root, with the virtual environment activated:

```powershell
py -m pip install -r requirements-dev.txt
```

## Run tests

```powershell
py -m pytest
```

These tests do not connect to PostgreSQL and do not download or initialize the
local embedding model. The embedding utility tests import its helper functions
but do not call the model-loading or embedding-generation functions.

The tests create a small PDF in memory using the project's existing PyMuPDF
dependency. No test documents or database records are created.
