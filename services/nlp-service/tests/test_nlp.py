from fastapi.testclient import TestClient

from app.main import app


def test_predict():
    client = TestClient(app)
    resp = client.post("/predict", json={"text": "I love this"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["service_name"] == "nlp-service"
    assert "data" in body


def test_metrics():
    client = TestClient(app)
    resp = client.get("/metrics")
    assert resp.status_code == 200
