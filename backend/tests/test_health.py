from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_ok():
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["data_source"] == "simulated"
    assert body["service"] == "talktrolley-api"


def test_mode_is_reported():
    response = client.get("/api/health")
    assert response.json()["mode"] in ("demo", "llm")
