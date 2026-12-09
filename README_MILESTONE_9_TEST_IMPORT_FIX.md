# Milestone 9 — Test import warning fix

The application PDF service already uses `import pymupdf`. The remaining
PyMuPDF deprecation warning was caused by the test files importing `fitz`
to create sample PDFs.

## Apply
Extract this ZIP into the project root and merge the `tests` folder.
Replace:
- `tests/test_pdf_service.py`
- `tests/test_api_integration.py`

No application behavior, dependencies, database settings, or stored data change.

## Verify
Run:

    py -m pytest

Expected: 29 tests pass and the `fitz` deprecation warning is gone.
