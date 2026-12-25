"""Run from the project root, no database needed: pip install httpx && python -m deploy.test_server"""
import os
from unittest.mock import MagicMock, patch

os.environ["DATABASE_URL"] = "postgresql://test"
with patch("psycopg.connect", MagicMock()) as connect:
    from fastapi.testclient import TestClient

    from deploy.server import app, token

    client = TestClient(app)
    body = {"symptoms": ["lethargy", "malaise", "dehydration"]}
    assert client.post("/api/predict", json=body).status_code == 401
    assert client.post("/api/predict", json=body, headers={"Authorization": "Bearer fake"}).status_code == 401
    for method, path, data in [("GET", "/api/symptoms", None), ("GET", "/api/my-history", None), ("DELETE", "/api/my-history/1", None),
                               ("POST", "/api/check-interactions", {"drugs": ["a", "b"]}), ("POST", "/api/chat", {"query": "flu"})]:
        assert client.request(method, path, json=data).status_code == 401, path
    connect.reset_mock()
    ok = client.post("/api/predict", json=body, headers={"Authorization": f"Bearer {token('sam')['access_token']}"})
    assert ok.status_code == 200 and ok.json()["saved"] and ok.json()["disease"]
    connect.assert_called_once()
print("ok")
