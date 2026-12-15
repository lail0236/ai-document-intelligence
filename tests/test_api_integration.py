import io

import pymupdf
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.document_embedding import DocumentEmbedding


@pytest.fixture()
def test_db(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    # These routers create sessions directly rather than using Depends(get_db).
    import app.api.embeddings as embeddings_api
    import app.api.qa as qa_api
    import app.api.search as search_api

    monkeypatch.setattr(embeddings_api, "SessionLocal", TestingSessionLocal)
    monkeypatch.setattr(qa_api, "SessionLocal", TestingSessionLocal)
    monkeypatch.setattr(search_api, "SessionLocal", TestingSessionLocal)

    yield TestingSessionLocal

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture()
def client(test_db):
    return TestClient(app)


def make_pdf(text="Assignment requirements: submit the source code and report."):
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    data = document.tobytes()
    document.close()
    return data


def test_root_and_health_endpoints(client):
    assert client.get("/").status_code == 200
    assert client.get("/health").json() == {"status": "healthy"}


def test_upload_rejects_non_pdf_filename(client):
    response = client.post(
        "/documents/upload",
        files={"file": ("notes.txt", b"not a pdf", "text/plain")},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF files are supported."


def test_upload_rejects_invalid_pdf_content(client):
    response = client.post(
        "/documents/upload",
        files={"file": ("broken.pdf", b"not really a pdf", "application/pdf")},
    )
    assert response.status_code == 400


def test_upload_persists_document_and_chunks(client, test_db):
    response = client.post(
        "/documents/upload",
        files={"file": ("assignment.pdf", make_pdf(), "application/pdf")},
    )
    assert response.status_code == 201
    payload = response.json()
    assert payload["filename"] == "assignment.pdf"
    assert payload["page_count"] == 1
    assert payload["chunk_count"] >= 1

    document_id = payload["document_id"]
    assert client.get(f"/documents/{document_id}").status_code == 200
    assert client.get("/documents/").json()[0]["id"] == document_id
    chunks = client.get(f"/documents/{document_id}/chunks")
    assert chunks.status_code == 200
    assert len(chunks.json()) == payload["chunk_count"]


def test_missing_document_returns_404(client):
    assert client.get("/documents/does-not-exist").status_code == 404
    assert client.get("/documents/does-not-exist/chunks").status_code == 404


def test_chunk_generation_validates_parameters(client):
    response = client.post("/documents/missing/chunks/generate?chunk_size=50&overlap=0")
    assert response.status_code == 400
    assert "chunk_size" in response.json()["detail"]


def test_embedding_endpoint_uses_local_embedding_function(client, monkeypatch):
    import app.api.embeddings as embeddings_api

    upload = client.post(
        "/documents/upload",
        files={"file": ("assignment.pdf", make_pdf(), "application/pdf")},
    )
    document_id = upload.json()["document_id"]
    monkeypatch.setattr(embeddings_api, "create_embeddings", lambda texts: [[1.0, 0.0, 0.0] for _ in texts])

    response = client.post(f"/documents/{document_id}/embeddings")
    assert response.status_code == 200
    assert response.json()["embeddings_created"] >= 1


def test_semantic_search_returns_saved_sources(client, monkeypatch):
    import app.api.embeddings as embeddings_api
    import app.api.search as search_api

    upload = client.post(
        "/documents/upload",
        files={"file": ("assignment.pdf", make_pdf(), "application/pdf")},
    )
    document_id = upload.json()["document_id"]
    monkeypatch.setattr(embeddings_api, "create_embeddings", lambda texts: [[1.0, 0.0, 0.0] for _ in texts])
    assert client.post(f"/documents/{document_id}/embeddings").status_code == 200
    monkeypatch.setattr(search_api, "create_embeddings", lambda texts: [[1.0, 0.0, 0.0]])

    response = client.post("/search/semantic", json={"query": "assignment requirements", "top_k": 3})
    assert response.status_code == 200
    assert response.json()["results"]
    assert response.json()["results"][0]["document_id"] == document_id


def test_qa_endpoint_returns_answer_and_sources(client, monkeypatch):
    import app.api.embeddings as embeddings_api
    import app.api.qa as qa_api

    upload = client.post(
        "/documents/upload",
        files={"file": ("assignment.pdf", make_pdf(), "application/pdf")},
    )
    document_id = upload.json()["document_id"]
    monkeypatch.setattr(embeddings_api, "create_embeddings", lambda texts: [[1.0, 0.0, 0.0] for _ in texts])
    assert client.post(f"/documents/{document_id}/embeddings").status_code == 200
    monkeypatch.setattr(qa_api, "create_embeddings", lambda texts: [[1.0, 0.0, 0.0]])

    response = client.post("/qa/ask", json={"query": "What are the assignment requirements?", "document_id": document_id})
    assert response.status_code == 200
    payload = response.json()
    assert payload["answer"]
    assert payload["sources"]
    assert payload["sources"][0]["document_id"] == document_id


def test_delete_document_removes_document_chunks_and_embeddings(client, test_db, monkeypatch):
    import app.api.embeddings as embeddings_api

    upload = client.post(
        "/documents/upload",
        files={"file": ("assignment.pdf", make_pdf(), "application/pdf")},
    )
    assert upload.status_code == 201
    document_id = upload.json()["document_id"]

    monkeypatch.setattr(
        embeddings_api,
        "create_embeddings",
        lambda texts: [[1.0, 0.0, 0.0] for _ in texts],
    )
    assert client.post(f"/documents/{document_id}/embeddings").status_code == 200

    with test_db() as db:
        assert db.query(Document).filter_by(id=document_id).count() == 1
        assert db.query(DocumentChunk).filter_by(document_id=document_id).count() > 0
        assert db.query(DocumentEmbedding).count() > 0

    response = client.delete(f"/documents/{document_id}")
    assert response.status_code == 204
    assert response.content == b""

    with test_db() as db:
        assert db.query(Document).filter_by(id=document_id).count() == 0
        assert db.query(DocumentChunk).filter_by(document_id=document_id).count() == 0
        assert db.query(DocumentEmbedding).count() == 0

    assert client.get(f"/documents/{document_id}").status_code == 404
    assert client.get(f"/documents/{document_id}/chunks").status_code == 404


def test_delete_missing_document_returns_404(client):
    response = client.delete("/documents/does-not-exist")
    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."


def test_regenerating_chunks_removes_stale_embeddings(client, test_db, monkeypatch):
    import app.api.embeddings as embeddings_api

    upload = client.post(
        "/documents/upload",
        files={"file": ("assignment.pdf", make_pdf("First paragraph.\n\nSecond paragraph."), "application/pdf")},
    )
    assert upload.status_code == 201
    document_id = upload.json()["document_id"]

    monkeypatch.setattr(
        embeddings_api,
        "create_embeddings",
        lambda texts: [[1.0, 0.0, 0.0] for _ in texts],
    )
    assert client.post(f"/documents/{document_id}/embeddings").status_code == 200

    with test_db() as db:
        old_chunk_ids = {
            row.id for row in db.query(DocumentChunk).filter_by(document_id=document_id).all()
        }
        assert old_chunk_ids
        assert db.query(DocumentEmbedding).count() == len(old_chunk_ids)

    regenerated = client.post(
        f"/documents/{document_id}/chunks/generate?chunk_size=100&overlap=10"
    )
    assert regenerated.status_code == 200

    with test_db() as db:
        new_chunk_ids = {
            row.id for row in db.query(DocumentChunk).filter_by(document_id=document_id).all()
        }
        assert new_chunk_ids
        assert db.query(DocumentEmbedding).count() == 0


def test_embedding_regeneration_updates_existing_rows_without_duplicates(client, test_db, monkeypatch):
    import app.api.embeddings as embeddings_api

    upload = client.post(
        "/documents/upload",
        files={"file": ("assignment.pdf", make_pdf(), "application/pdf")},
    )
    document_id = upload.json()["document_id"]
    monkeypatch.setattr(
        embeddings_api,
        "create_embeddings",
        lambda texts: [[1.0, 0.0, 0.0] for _ in texts],
    )

    first = client.post(f"/documents/{document_id}/embeddings")
    assert first.status_code == 200
    first_count = first.json()["embeddings_created"]
    assert first_count > 0

    second = client.post(f"/documents/{document_id}/embeddings")
    assert second.status_code == 200
    assert second.json()["embeddings_created"] == 0

    with test_db() as db:
        chunk_count = db.query(DocumentChunk).filter_by(document_id=document_id).count()
        embedding_count = db.query(DocumentEmbedding).count()
        assert embedding_count == chunk_count == first_count
