from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.documents import router as documents_router
from app.core.database import Base, engine
from app.models.document import Document  # Import model so SQLAlchemy registers it.


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables if they do not exist yet.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AI Document Intelligence Platform",
    description="An AI-powered platform for uploading, analyzing, and querying documents.",
    version="0.3.0",
    lifespan=lifespan,
)

app.include_router(documents_router)


@app.get("/")
def root():
    return {
        "message": "AI Document Intelligence Platform is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "AI Document Intelligence Platform",
    }
