from hashlib import sha256

import pytest
from fastapi.testclient import TestClient

from app.api.v1.documents import MAX_BYTES, MAX_FILES
from app.main import create_app


@pytest.fixture
def client():
    with TestClient(create_app()) as test_client:
        yield test_client


def test_health(client):
    assert client.get("/api/v1/health").json() == {"status": "ok"}


def test_analyze(client):
    text = "Привет, NLP-мир!\nПривет."
    response = client.post("/api/v1/text/analyze", json={"text": text})
    assert response.status_code == 200
    assert response.json() == {
        "characters": len(text),
        "words": 3,
        "unique_words": 2,
        "top_words": {"привет": 2, "nlp-мир": 1},
    }


@pytest.mark.parametrize("text", ["", " \n", "a" * 10_001])
def test_invalid_text(client, text):
    assert client.post("/api/v1/text/analyze", json={"text": text}).status_code == 422


def test_upload(client):
    content = "Пример".encode()
    response = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("пример.TXT", content)), ("files", ("notes.md", b"# Title"))],
    )
    assert response.status_code == 200
    assert response.json() == [
        {"name": "пример.TXT", "size_bytes": len(content), "sha256": sha256(content).hexdigest()},
        {"name": "notes.md", "size_bytes": 7, "sha256": sha256(b"# Title").hexdigest()},
    ]


@pytest.mark.parametrize(
    ("files", "status"),
    [
        ([], 422),
        ([("empty.txt", b"")], 422),
        ([("notes.md", b"a"), ("bad.zip", b"b")], 415),
        ([("doc.pdf", b"x" * (MAX_BYTES + 1))], 413),
        ([("file.docx", b"x")] * (MAX_FILES + 1), 422),
    ],
    ids=["missing", "empty", "unsupported", "too-large", "too-many"],
)
def test_invalid_documents(client, files, status):
    response = client.post("/api/v1/documents/upload", files=[("files", f) for f in files])
    assert response.status_code == status
