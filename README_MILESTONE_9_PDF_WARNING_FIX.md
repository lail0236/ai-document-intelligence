# Milestone 9 — PDF deprecation warning fix

This update changes the deprecated `fitz` import to the supported `pymupdf`
import. It does not change PDF extraction behavior.

## Apply
Extract this ZIP into the project root and allow the `app` folder to merge.
Replace `app/services/pdf_service.py`.

## Verify
Run:

    py -m pytest

Expected: the existing 29 tests pass, and the PyMuPDF `fitz` deprecation
warning should no longer appear.

No dependencies, environment variables, database settings, or stored data
are changed.
