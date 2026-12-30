import pytest
from fastapi.testclient import TestClient

from app.main import app

HOT_DRY = {"temperature": 38, "rh": 30, "ws": 15, "rain": 0}
COOL_WET = {"temperature": 24, "rh": 85, "ws": 15, "rain": 8}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:   # "with" makes the startup code run
        yield c


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_predictions_make_sense(client):
    hot = client.post("/predict", json=HOT_DRY).json()
    wet = client.post("/predict", json=COOL_WET).json()
    assert hot["fire"] is True
    assert wet["fire"] is False
    assert hot["probability"] > wet["probability"]


def test_uses_saved_threshold(client):
    r = client.post("/predict", json=HOT_DRY).json()
    assert r["fire"] == (r["probability"] >= r["threshold"])


@pytest.mark.parametrize("bad", [
    {**HOT_DRY, "rh": 140},
    {**HOT_DRY, "rain": -1},
    {**HOT_DRY, "temperature": "hot"},
    {"temperature": 38},
])
def test_bad_input_is_rejected(client, bad):
    assert client.post("/predict", json=bad).status_code == 422
