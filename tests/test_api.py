"""
Tests for the FastAPI backend.
Run from project root:
    pytest tests/ -v
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from src.api.main import app, ALERTS

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "alerts" in data
    assert "timestamp" in data


def test_get_alerts_returns_list():
    response = client.get("/alerts")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "alerts" in data
    assert isinstance(data["alerts"], list)


def test_get_alerts_pagination():
    response = client.get("/alerts?page=1&page_size=5")
    assert response.status_code == 200
    data = response.json()
    assert len(data["alerts"]) <= 5


def test_get_alerts_filter_severity():
    response = client.get("/alerts?severity=High")
    assert response.status_code == 200
    data = response.json()
    for alert in data["alerts"]:
        assert alert["severity"] == "High"


def test_get_alert_not_found():
    response = client.get("/alerts/999999")
    assert response.status_code == 404


def test_stats_endpoint():
    response = client.get("/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_alerts" in data
    assert "severity_breakdown" in data
    assert "category_breakdown" in data
    assert "false_positive_rate" in data


def test_submit_verdict():
    """Test that a verdict can be submitted for an existing alert."""
    if not ALERTS:
        pytest.skip("No alerts loaded — run triage engine first")

    alert_id = ALERTS[0]["alert_id"]
    response = client.post(
        f"/alerts/{alert_id}/verdict",
        json={"verdict": "TP", "analyst_notes": "Confirmed DoS attack"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["verdict"] == "TP"


def test_submit_verdict_invalid_alert():
    response = client.post(
        "/alerts/999999/verdict",
        json={"verdict": "TP"}
    )
    assert response.status_code == 404


def test_severity_endpoint():
    for level in ["Critical", "High", "Medium", "Low"]:
        response = client.get(f"/alerts/severity/{level}")
        assert response.status_code == 200
        data = response.json()
        assert data["severity"] == level


def test_invalid_severity():
    response = client.get("/alerts/severity/InvalidLevel")
    assert response.status_code == 400
