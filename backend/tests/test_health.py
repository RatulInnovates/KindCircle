import pytest
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


@pytest.mark.parametrize("up, expected", [(True, "ok"), (False, "down")])
def test_health_reports_database(monkeypatch, up, expected):
    monkeypatch.setattr(main, "database_ok", lambda: up)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["db"] == expected


def test_errors_use_contract_shape():
    response = client.get("/nope")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"
