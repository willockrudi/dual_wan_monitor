import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_wallboard():
    r = client.get("/")
    assert r.status_code == 200
    assert "DUAL ISP STATUS" in r.text

def test_detail():
    r = client.get("/detail")
    assert r.status_code == 200
    assert "WAN Monitor Detail" in r.text

def test_export_csv():
    r = client.get("/export/events.csv")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/csv")

def test_export_json():
    r = client.get("/export/events.json")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("application/json")

def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
