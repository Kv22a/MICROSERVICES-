import base64
import os
from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

os.environ["SKIP_MODEL_LOAD"] = "true"

from app.main import app


def test_predict_base64():
    client = TestClient(app)
    img = Image.new("RGB", (1, 1), color="white")
    buf = BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()

    resp = client.post("/predict", json={"image_base64": b64})
    assert resp.status_code == 200
    body = resp.json()
    assert body["service_name"] == "vision-service"
    assert body["data"]


def test_metrics():
    client = TestClient(app)
    resp = client.get("/metrics")
    assert resp.status_code == 200
