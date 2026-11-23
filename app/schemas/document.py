from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    page_count: int
    raw_character_count: int
    cleaned_character_count: int
    raw_text: str
    cleaned_text: str
