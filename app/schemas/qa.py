from pydantic import BaseModel, Field


class QuestionAnswerRequest(BaseModel):
    query: str = Field(min_length=3, max_length=2000)
    document_id: str | None = None
    top_k: int = Field(default=5, ge=1, le=10)


class QuestionSource(BaseModel):
    document_id: str
    filename: str
    chunk_id: int
    chunk_index: int
    similarity_score: float
    excerpt: str


class QuestionAnswerResponse(BaseModel):
    question: str
    answer: str
    answer_type: str
    sources: list[QuestionSource]
    message: str
