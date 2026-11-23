# Milestone 2: PDF Upload and Text Extraction

This milestone adds an endpoint that accepts text-based PDF files and extracts their text.

## Features

- PDF upload endpoint
- Basic file validation
- 10 MB upload limit
- PDF text extraction with PyMuPDF
- Page count and character count
- Unique document ID for each upload
- Clear errors for invalid, empty, encrypted, corrupted, or textless PDFs

## Install dependencies

Activate your virtual environment, then run:

```powershell
python -m pip install -r requirements.txt
```

## Run the application

```powershell
python -m uvicorn app.main:app --reload
```

## Test the endpoint

Open:

http://127.0.0.1:8000/docs

Find **Documents → POST /documents/upload**, click **Try it out**, choose a PDF, and click **Execute**.

The response includes extracted text and basic metadata.

## Current limitations

- Files are processed in memory and are not permanently saved.
- Only text-based PDFs are supported.
- Scanned PDFs need OCR, which will be added in a future milestone.
- Upload size is limited to 10 MB.
