import pytest
from unittest.mock import AsyncMock


def test_health_check(client, mock_firestore):
    """Test GET /health endpoint."""
    # Mock Firestore to return success
    mock_doc = AsyncMock()
    mock_doc.get = AsyncMock(return_value=AsyncMock(exists=False))

    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["status"] == "ok"
    assert "version" in data["data"]
    assert "environment" in data["data"]


def test_health_check_structure(client):
    """Test health check response structure."""
    response = client.get("/health")

    assert response.status_code == 200
    assert "success" in response.json()
    assert "data" in response.json()
    assert response.json()["success"] is True
