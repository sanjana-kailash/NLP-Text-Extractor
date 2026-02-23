from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_extract_endpoint():
    payload = {
        "text": "I am Sam from Microsoft. Reach me at sam@example.com on April 4, 2025."
    }
    response = client.post("/extract", json=payload)
    data = response.json()

    assert response.status_code == 200
    assert "extraction_id" in data
    assert "created_at" in data
    assert "entities" in data
    assert "emails" in data["entities"]
    assert "sam@example.com" in data["entities"]["emails"]


def test_extract_file_endpoint():
    file_content = b"John works at OpenAI in San Francisco. Email john@openai.com."
    response = client.post(
        "/extract/file",
        files={"file": ("sample.txt", file_content, "text/plain")},
    )
    data = response.json()

    assert response.status_code == 200
    assert data["extraction_id"] > 0
    assert "john@openai.com" in data["entities"]["emails"]


def test_records_endpoint():
    response = client.get("/records", params={"limit": 5})
    data = response.json()

    assert response.status_code == 200
    assert isinstance(data, list)
