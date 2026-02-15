"""Tests for health check endpoint."""

from fastapi.testclient import TestClient

from apps.api.app.main import app


client = TestClient(app)


def test_health_status():
    """Test that health endpoint returns ok status."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_health_has_request_id():
    """Test that health response includes request_id."""
    response = client.get("/health")
    assert response.status_code == 200
    assert "request_id" in response.json()


def test_health_request_id_in_header():
    """Test that X-Request-ID header is propagated."""
    custom_request_id = "test-request-id-123"
    response = client.get("/health", headers={"X-Request-ID": custom_request_id})
    assert response.status_code == 200
    assert response.headers.get("X-Request-ID") == custom_request_id
