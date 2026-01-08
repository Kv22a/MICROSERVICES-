from fastapi.testclient import TestClient

from app.main import app


def test_healthz():
    client = TestClient(app)
    resp = client.get("/healthz")
    assert resp.status_code == 200


def test_api_key_required():
    client = TestClient(app)
    resp = client.post("/nlp/predict", json={"text": "hi"})
    assert resp.status_code == 401


def test_proxy_success(monkeypatch):
    class DummyResponse:
        status_code = 200
        content = b"{}"

        def json(self):
            return {
                "request_id": "test",
                "service_name": "nlp-service",
                "model_version": "1.0.0",
                "inference_ms": 1.0,
                "data": {"label": "neutral"},
            }

    async def dummy_forward(url, payload, headers):
        return DummyResponse()

    monkeypatch.setattr("app.main.forward_request", dummy_forward)

    client = TestClient(app)
    resp = client.post(
        "/nlp/predict",
        headers={"X-API-Key": "devkey"},
        json={"text": "hello"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["service_name"] == "nlp-service"
