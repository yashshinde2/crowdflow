"""Integration tests for API endpoints."""

import pytest


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/api/health/")
    assert response.status_code == 200
    assert "status" in response.json()


def test_liveness_probe(client):
    """Test liveness probe."""
    response = client.get("/api/health/live")
    assert response.status_code == 200
    assert response.json()["status"] == "alive"


def test_simulation_start(client):
    """Test simulation start endpoint."""
    response = client.post("/api/simulation/start", json={
        "event_id": "test-event",
        "agent_count": 1000,
        "arrival_rate": 100.0
    })
    assert response.status_code == 200
    assert response.json()["status"] == "started"


def test_list_predictions(client):
    """Test predictions listing."""
    response = client.get("/api/predictions/")
    assert response.status_code == 200
    assert "predictions" in response.json()


def test_get_crowd_metrics(client):
    """Test crowd metrics endpoint."""
    response = client.get("/api/crowd/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "total_crowd" in data
    assert "density" in data
