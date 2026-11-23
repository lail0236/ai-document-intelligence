from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import Base, engine
from app.models.document import Document  # noqa: F401
from app.models.document_chunk import DocumentChunk  # noqa: F401
from app.api.documents import router as documents_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Document Intelligence Platform",
    description="Upload, extract, clean, store, and chunk PDF documents.",
    version="0.5.0",
    lifespan=lifespan,
)

app.include_router(documents_router)


@app.get("/")
def root():
    return {"message": "AI Document Intelligence Platform is running."}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
