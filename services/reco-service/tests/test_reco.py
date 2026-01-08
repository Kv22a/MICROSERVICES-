from fastapi.testclient import TestClient

from app.main import app


def test_recommend():
    client = TestClient(app)
    resp = client.post("/recommend", json={"user_id": "u1", "history": ["item-1"], "limit": 3})
    assert resp.status_code == 200
    body = resp.json()
    assert body["service_name"] == "reco-service"
    assert body["data"]["recommendations"]


def test_metrics():
    client = TestClient(app)
    resp = client.get("/metrics")
    assert resp.status_code == 200
