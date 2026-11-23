from fastapi import FastAPI

app = FastAPI(
    title="AI Document Intelligence Platform",
    description="An AI-powered platform for uploading, analyzing, and querying documents.",
    version="0.1.0",
)


@app.get("/")
def root():
    return {
        "message": "AI Document Intelligence Platform is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "AI Document Intelligence Platform"
    }