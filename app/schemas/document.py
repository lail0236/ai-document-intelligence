from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    page_count: int
    raw_character_count: int
    cleaned_character_count: int
    raw_text: str
    cleaned_text: str
    uploaded_at: datetime
    chunk_count: int = 0


class DocumentListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    page_count: int
    raw_character_count: int
    cleaned_character_count: int
    uploaded_at: datetime


class DocumentDetailResponse(DocumentListItem):
    raw_text: str
    cleaned_text: str
