from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_add_and_read_note():
    note = client.post("/notes", json={"text": "hello"}).json()
    assert client.get(f"/notes/{note['id']}").json()["text"] == "hello"

def test_errors():
    assert client.get("/notes/999").status_code == 404
    assert client.post("/notes", json={"text": "crash"}).status_code == 500
