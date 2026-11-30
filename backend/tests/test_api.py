import uuid
from fastapi.testclient import TestClient
from app.main import app


def test_converse_add_compare_and_confirm_flow():
    session_id = f"test-{uuid.uuid4()}"
    with TestClient(app) as client:
        added = client.post("/api/converse", json={
            "session_id": session_id,
            "transcript": "2 litre doodh, ek bread, 10 eggs, tomato 1 kilo beku",
            "language": "auto",
        })
        assert added.status_code == 200
        assert len(added.json()["list"]) == 4

        compared = client.post(f"/api/compare/{session_id}")
        assert compared.status_code == 200
        assert compared.json()["source"] == "simulated"

        retailer = compared.json()["recommended_platform"]
        chosen = client.post("/api/converse", json={
            "session_id": session_id,
            "transcript": f"go with {retailer}",
            "language": "en",
        })
        assert chosen.json()["state"] == "awaiting_confirmation"

        confirmed = client.post("/api/converse", json={
            "session_id": session_id,
            "transcript": "yes, continue",
            "language": "en",
        })
        assert confirmed.json()["state"] == "handoff_ready"
        assert "no cart was created" in confirmed.json()["assistant_message"].lower()


def test_go_with_cheapest_waits_for_explicit_approval():
    session_id = f"test-{uuid.uuid4()}"
    with TestClient(app) as client:
        client.post("/api/converse", json={
            "session_id": session_id,
            "transcript": "2 litre milk and 6 eggs",
            "language": "en",
        })
        client.post(f"/api/compare/{session_id}")
        chosen = client.post("/api/converse", json={
            "session_id": session_id,
            "transcript": "go with cheapest",
            "language": "en",
        })
        assert chosen.json()["state"] == "awaiting_confirmation"
        assert chosen.json()["selected_retailer"] in {"zepto", "instamart"}
