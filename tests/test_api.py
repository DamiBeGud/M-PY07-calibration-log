import psycopg
from calibration_log import app as service
from fastapi.testclient import TestClient

client = TestClient(service.app)


def test_validation_runs_before_database_access():
    assert client.post("/readings", json={"reference": "only-ref", "instrument": "probe", "value": True}).status_code == 422
    assert client.get("/readings", params={"instrument": "probe", "min": 2, "max": 1}).status_code == 400


def test_readiness_reports_unavailable_database(monkeypatch):
    def disconnected():
        raise psycopg.OperationalError("synthetic connection error")

    monkeypatch.setattr(service, "db", disconnected)
    assert client.get("/health/live").status_code == 200
    response = client.get("/health/ready")
    assert response.status_code == 503
    assert response.json() == {"detail": "database_unavailable"}
