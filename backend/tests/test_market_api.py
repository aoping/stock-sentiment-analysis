import pytest
import os
os.environ["DASHBOARD_PASSWORD"] = "testpass"
os.environ["JWT_SECRET_KEY"] = "test_secret_key_at_least_32_characters_long"

from fastapi.testclient import TestClient
from unittest.mock import patch

MOCK_SNAPSHOT = {
    "timestamp": "2026-04-24T14:32:05+00:00",
    "stale": False,
    "fear_greed": {"value": 72.0, "label": "贪婪"},
    "indices": {
        "sh": {"current": 3312.45, "change_pct": 1.23},
        "sz": {"current": 10891.23, "change_pct": 0.87},
        "cyb": {"current": 2156.78, "change_pct": 1.45},
    },
    "volume": {"sh_vol": 3821.5, "sz_vol": 5123.2, "unit": "手"},
    "limit_up_down": {"limit_up": 87, "limit_down": 12},
    "north_flow": {"sh": 23.4, "sz": -5.6, "total": 17.8, "unit": "亿元"},
    "margin": {"balance": 15234.5, "change": 123.4, "unit": "亿元"},
    "breadth": {"advance": 2341, "decline": 1023, "ratio": 0.696},
    "technical": {"rsi_14": 58.3, "macd_signal": "多头"},
    "volatility": {"hv_20": 18.5, "hv_60": 22.1},
}


@pytest.fixture
def client():
    with patch("app.services.scheduler.refresh_snapshot"), \
         patch("app.services.scheduler.start_scheduler"):
        from app.main import app
        return TestClient(app)


def test_login_success(client):
    resp = client.post("/api/auth/login", json={"password": "testpass"})
    assert resp.status_code == 200
    assert "token" in resp.json()


def test_login_wrong_password(client):
    resp = client.post("/api/auth/login", json={"password": "wrong"})
    assert resp.status_code == 401


def test_snapshot_requires_auth(client):
    resp = client.get("/api/market/snapshot")
    # FastAPI HTTPBearer 在新版本（>=0.100）中无 token 时返回 401
    assert resp.status_code in (401, 403)


def test_snapshot_returns_data(client):
    login = client.post("/api/auth/login", json={"password": "testpass"})
    token = login.json()["token"]
    with patch("app.api.market.get_cached_snapshot", return_value=MOCK_SNAPSHOT):
        resp = client.get("/api/market/snapshot", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["fear_greed"]["value"] == 72.0
