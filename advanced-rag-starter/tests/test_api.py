from fastapi.testclient import TestClient
from app.main import app
from app.api import routes

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_upload_text_document(monkeypatch):
    monkeypatch.setattr(routes.rag_service, "ingest", lambda text, source: 2)
    response = client.post(
        "/documents/upload",
        files={"file": ("notes.txt", b"Some useful content", "text/plain")},
    )
    assert response.status_code == 200
    assert response.json()["chunks_added"] == 2

def test_chat_uses_service(monkeypatch):
    monkeypatch.setattr(
        routes.rag_service, "answer",
        lambda question, top_k: {"answer": "Test answer", "sources": []},
    )
    response = client.post("/chat", json={"question": "What is this about?", "top_k": 2})
    assert response.status_code == 200
    assert response.json()["answer"] == "Test answer"
