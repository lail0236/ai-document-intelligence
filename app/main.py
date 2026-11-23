from fastapi import FastAPI
from app.api.documents import router as documents_router

app = FastAPI(
    title="AI Document Intelligence Platform",
    description="An AI-powered platform for uploading, analyzing, and querying documents.",
    version="0.2.0",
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
