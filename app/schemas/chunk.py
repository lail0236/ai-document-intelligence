from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentChunkResponse(BaseModel):
    id: int
    document_id: str
    chunk_index: int
    content: str
    character_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChunkGenerationResponse(BaseModel):
    document_id: str
    chunk_count: int
    chunk_size: int
    overlap: int
    chunks: list[DocumentChunkResponse]
