from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import Base, engine
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.document_embedding import DocumentEmbedding
from app.api.documents import router as documents_router
from app.api.embeddings import router as embeddings_router
from app.api.search import router as search_router
from app.api.qa import router as qa_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Document Intelligence Platform",
    description="Upload, process, store, semantically search, and ask questions about PDF documents.",
    version="0.7.0",
    lifespan=lifespan,
)

app.include_router(documents_router)
app.include_router(embeddings_router)
app.include_router(search_router)
app.include_router(qa_router)


@app.get("/")
def root():
    return {"message": "AI Document Intelligence Platform is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
