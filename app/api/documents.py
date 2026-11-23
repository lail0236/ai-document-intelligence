from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, status, UploadFile

from app.schemas.document import DocumentUploadResponse
from app.services.pdf_service import extract_pdf_text
from app.services.text_cleaner import clean_extracted_text

router = APIRouter(prefix="/documents", tags=["Documents"])

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_200_OK,
)
async def upload_document(file: UploadFile = File(...)):
    """Upload a text-based PDF, extract its text, and return raw and cleaned text."""

    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A filename is required.",
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported.",
        )

    file_bytes = await file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is empty.",
        )

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File exceeds the 10 MB upload limit.",
        )

    if not file_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file does not appear to be a valid PDF.",
        )

    try:
        page_count, raw_text = extract_pdf_text(file_bytes)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    cleaned_text = clean_extracted_text(raw_text)

    return DocumentUploadResponse(
        document_id=str(uuid4()),
        filename=file.filename,
        page_count=page_count,
        raw_character_count=len(raw_text),
        cleaned_character_count=len(cleaned_text),
        raw_text=raw_text,
        cleaned_text=cleaned_text,
    )
