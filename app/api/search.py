from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.document_embedding import DocumentEmbedding
from app.schemas.embedding import SemanticSearchRequest, SemanticSearchResponse, SemanticSearchResult
from app.services.embedding_service import (
    EmbeddingConfigurationError,
    cosine_similarity,
    create_embeddings,
    deserialize_embedding,
)

router = APIRouter(prefix="/search", tags=["Semantic Search"])


@router.post("/semantic", response_model=SemanticSearchResponse)
def semantic_search(request: SemanticSearchRequest):
    db: Session = SessionLocal()
    try:
        try:
            query_vector = create_embeddings([request.query])[0]
        except EmbeddingConfigurationError as exc:
            raise HTTPException(status_code=500, detail=str(exc))
        except Exception as exc:
            raise HTTPException(status_code=502, detail=f"Local embedding error: {exc}")

        statement = (
            select(DocumentEmbedding, DocumentChunk, Document)
            .join(DocumentChunk, DocumentEmbedding.chunk_id == DocumentChunk.id)
            .join(Document, DocumentChunk.document_id == Document.id)
        )
        if request.document_id:
            statement = statement.where(Document.id == request.document_id)

        rows = db.execute(statement).all()
        if not rows:
            raise HTTPException(
                status_code=404,
                detail="No embeddings found. Generate embeddings for a document first.",
            )

        scored = []
        for embedding, chunk, document in rows:
            score = cosine_similarity(query_vector, deserialize_embedding(embedding.embedding_json))
            scored.append((score, chunk, document))
        scored.sort(key=lambda item: item[0], reverse=True)

        results = [
            SemanticSearchResult(
                chunk_id=chunk.id,
                document_id=document.id,
                filename=document.filename,
                chunk_index=chunk.chunk_index,
                content=chunk.content,
                similarity_score=round(score, 6),
            )
            for score, chunk, document in scored[: request.top_k]
        ]
        return SemanticSearchResponse(query=request.query, results=results)
    finally:
        db.close()
