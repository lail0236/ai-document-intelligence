from pydantic import BaseModel, Field


class EmbeddingGenerationResponse(BaseModel):
    document_id: str
    chunk_count: int
    embeddings_created: int
    model: str
    message: str


class SemanticSearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=2000)
    document_id: str | None = None
    top_k: int = Field(default=5, ge=1, le=10)


class SemanticSearchResult(BaseModel):
    chunk_id: int
    document_id: str
    filename: str
    chunk_index: int
    content: str
    similarity_score: float


class SemanticSearchResponse(BaseModel):
    query: str
    results: list[SemanticSearchResult]
