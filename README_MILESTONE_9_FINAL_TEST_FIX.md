# Milestone 9 — Integration test correction

This update fixes the document-list assertion to match the actual API response:
the list endpoint returns the identifier under `id` (not `document_id`).

It also retains the `pymupdf` import in the test file to avoid the deprecated
`fitz` import warning.

## Apply
Extract this ZIP into the project root and merge the `tests` folder.
Replace `tests/test_api_integration.py`.

## Verify
Run:

    py -m pytest

Expected: 29 tests pass with no PyMuPDF deprecation warning.
