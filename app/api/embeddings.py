from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.document_embedding import DocumentEmbedding
from app.schemas.embedding import EmbeddingGenerationResponse
from app.services.embedding_service import (
    EmbeddingConfigurationError,
    create_embeddings,
    serialize_embedding,
)
from app.core.config import settings

router = APIRouter(prefix="/documents", tags=["Embeddings"])


@router.post("/{document_id}/embeddings", response_model=EmbeddingGenerationResponse)
def generate_document_embeddings(document_id: str):
    db: Session = SessionLocal()
    try:
        document = db.get(Document, document_id)
        if document is None:
            raise HTTPException(status_code=404, detail="Document not found")

        chunks = db.scalars(
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
        ).all()
        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="This document has no chunks. Generate chunks first.",
            )

        try:
            vectors = create_embeddings([chunk.content for chunk in chunks])
        except EmbeddingConfigurationError as exc:
            raise HTTPException(status_code=500, detail=str(exc))
        except Exception as exc:
            raise HTTPException(status_code=502, detail=f"Local embedding error: {exc}")

        created = 0
        for chunk, vector in zip(chunks, vectors):
            existing = db.scalar(
                select(DocumentEmbedding).where(DocumentEmbedding.chunk_id == chunk.id)
            )
            if existing:
                existing.embedding_json = serialize_embedding(vector)
                existing.model = settings.embedding_model
            else:
                db.add(
                    DocumentEmbedding(
                        chunk_id=chunk.id,
                        embedding_json=serialize_embedding(vector),
                        model=settings.embedding_model,
                    )
                )
                created += 1

        db.commit()
        return EmbeddingGenerationResponse(
            document_id=document_id,
            chunk_count=len(chunks),
            embeddings_created=created,
            model=settings.embedding_model,
            message=(
                "Embeddings generated and saved successfully."
                if created == len(chunks)
                else f"Embeddings saved successfully; {created} new and {len(chunks) - created} refreshed."
            ),
        )
    except HTTPException:
        db.rollback()
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Could not save embeddings: {exc}")
    finally:
        db.close()
