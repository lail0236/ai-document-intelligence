from fastapi import APIRouter, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.document_embedding import DocumentEmbedding
from app.schemas.qa import (
    QuestionAnswerRequest,
    QuestionAnswerResponse,
    QuestionSource,
)
from app.services.embedding_service import (
    EmbeddingConfigurationError,
    cosine_similarity,
    create_embeddings,
    deserialize_embedding,
)
from app.services.qa_service import build_extractive_answer

router = APIRouter(prefix="/qa", tags=["Question Answering (RAG)"])


@router.post("/ask", response_model=QuestionAnswerResponse)
def ask_question(request: QuestionAnswerRequest):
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
                detail="No embedded document chunks found. Generate embeddings first.",
            )

        scored = []
        for embedding, chunk, document in rows:
            score = cosine_similarity(
                query_vector, deserialize_embedding(embedding.embedding_json)
            )
            scored.append((score, chunk, document))
        scored.sort(key=lambda item: item[0], reverse=True)
        best_matches = scored[: request.top_k]

        answer, selected_sentences = build_extractive_answer(
            request.query,
            [(score, chunk.content) for score, chunk, _ in best_matches],
        )

        if not selected_sentences:
            answer = (
                "I couldn't identify a sufficiently relevant passage in the indexed "
                "documents to answer this question. Try rephrasing it or asking about "
                "a specific topic covered in the document."
            )

        sources = [
            QuestionSource(
                document_id=document.id,
                filename=document.filename,
                chunk_id=chunk.id,
                chunk_index=chunk.chunk_index,
                similarity_score=round(score, 6),
                excerpt=chunk.content[:700],
            )
            for score, chunk, document in best_matches
        ]

        return QuestionAnswerResponse(
            question=request.query,
            answer=answer,
            answer_type="extractive",
            sources=sources,
            message=(
                "Answer assembled from relevant document passages. The source "
                "excerpts are provided so you can verify the answer."
            ),
        )
    finally:
        db.close()
