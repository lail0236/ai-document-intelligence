from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, status, UploadFile
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.document_embedding import DocumentEmbedding
from app.schemas.document import (
    DocumentDetailResponse,
    DocumentListItem,
    DocumentUploadResponse,
)
from app.schemas.chunk import DocumentChunkResponse, ChunkGenerationResponse
from app.services.pdf_service import extract_pdf_text
from app.services.text_cleaner import clean_extracted_text
from app.services.chunking_service import chunk_text

router = APIRouter(prefix="/documents", tags=["Documents"])

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024
DEFAULT_CHUNK_SIZE = 1000
DEFAULT_OVERLAP = 150


def _add_chunks(db: Session, document_id: str, text: str, chunk_size: int, overlap: int):
    contents = chunk_text(text, max_chars=chunk_size, overlap=overlap)
    records = [
        DocumentChunk(
            document_id=document_id,
            chunk_index=index,
            content=content,
            character_count=len(content),
        )
        for index, content in enumerate(contents)
    ]
    db.add_all(records)
    return records


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Upload, extract, clean, chunk, and persist a text-based PDF."""

    if not file.filename:
        raise HTTPException(status_code=400, detail="A filename is required.")
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File exceeds the 10 MB upload limit.")
    if not file_bytes.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="The uploaded file does not appear to be a valid PDF.")

    try:
        page_count, raw_text = extract_pdf_text(file_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    cleaned_text = clean_extracted_text(raw_text)
    document = Document(
        id=str(uuid4()),
        filename=file.filename,
        page_count=page_count,
        raw_character_count=len(raw_text),
        cleaned_character_count=len(cleaned_text),
        raw_text=raw_text,
        cleaned_text=cleaned_text,
    )

    try:
        db.add(document)
        db.flush()
        chunks = _add_chunks(db, document.id, cleaned_text, DEFAULT_CHUNK_SIZE, DEFAULT_OVERLAP)
        db.commit()
        db.refresh(document)
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="The document was processed but could not be saved.",
        ) from exc

    return DocumentUploadResponse(
        document_id=document.id,
        filename=document.filename,
        page_count=document.page_count,
        raw_character_count=document.raw_character_count,
        cleaned_character_count=document.cleaned_character_count,
        raw_text=document.raw_text,
        cleaned_text=document.cleaned_text,
        uploaded_at=document.uploaded_at,
        chunk_count=len(chunks),
    )


@router.get("/", response_model=list[DocumentListItem])
def list_documents(db: Session = Depends(get_db)):
    """Return saved documents, newest first, without full text."""
    return db.query(Document).order_by(Document.uploaded_at.desc()).all()


@router.get("/{document_id}", response_model=DocumentDetailResponse)
def get_document(document_id: str, db: Session = Depends(get_db)):
    """Retrieve one saved document, including extracted text."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: str, db: Session = Depends(get_db)):
    """Delete a document and all of its dependent chunks and embeddings."""
    document = db.get(Document, document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found.")

    try:
        chunk_ids = select(DocumentChunk.id).where(
            DocumentChunk.document_id == document_id
        )
        db.execute(
            delete(DocumentEmbedding).where(DocumentEmbedding.chunk_id.in_(chunk_ids))
        )
        db.execute(
            delete(DocumentChunk).where(DocumentChunk.document_id == document_id)
        )
        db.delete(document)
        db.commit()
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="The document could not be deleted.",
        ) from exc


@router.get("/{document_id}/chunks", response_model=list[DocumentChunkResponse])
def get_document_chunks(document_id: str, db: Session = Depends(get_db)):
    """Retrieve the document's chunks in their original order."""
    if db.get(Document, document_id) is None:
        raise HTTPException(status_code=404, detail="Document not found.")

    return db.scalars(
        select(DocumentChunk)
        .where(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.chunk_index)
    ).all()


@router.post("/{document_id}/chunks/generate", response_model=ChunkGenerationResponse)
def generate_document_chunks(
    document_id: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_OVERLAP,
    db: Session = Depends(get_db),
):
    """Generate or regenerate chunks for a previously saved document."""
    if chunk_size < 100 or chunk_size > 5000:
        raise HTTPException(status_code=400, detail="chunk_size must be between 100 and 5000.")
    if overlap < 0 or overlap >= chunk_size:
        raise HTTPException(status_code=400, detail="overlap must be non-negative and smaller than chunk_size.")

    document = db.get(Document, document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found.")

    try:
        # Chunk IDs are replaced during regeneration. Remove their embeddings
        # explicitly first so stale vectors cannot remain orphaned in databases
        # (such as SQLite test databases) that do not enforce FK cascades by default.
        old_chunk_ids = select(DocumentChunk.id).where(
            DocumentChunk.document_id == document_id
        )
        db.execute(
            delete(DocumentEmbedding).where(DocumentEmbedding.chunk_id.in_(old_chunk_ids))
        )
        db.execute(
            delete(DocumentChunk).where(DocumentChunk.document_id == document_id)
        )
        _add_chunks(db, document_id, document.cleaned_text, chunk_size, overlap)
        db.commit()

        saved_chunks = db.scalars(
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
        ).all()

        return ChunkGenerationResponse(
            document_id=document_id,
            chunk_count=len(saved_chunks),
            chunk_size=chunk_size,
            overlap=overlap,
            chunks=saved_chunks,
        )
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Chunk generation failed.") from exc
