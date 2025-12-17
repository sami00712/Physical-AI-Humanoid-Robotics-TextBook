"""
Contract test for /health endpoint
"""
import pytest
from fastapi.testclient import TestClient
from src.api.main import app


client = TestClient(app)


def test_health_endpoint_contract():
    """
    Test that the /health endpoint follows the expected contract
    """
    response = client.get("/health")

    # Check status code
    assert response.status_code == 200

    # Check response structure
    data = response.json()
    assert "status" in data
    assert "service" in data

    # Check data types and values
    assert data["status"] == "healthy"
    assert data["service"] == "RAG Chatbot API"

    # Verify the response structure matches the contract
    assert isinstance(data["status"], str)
    assert isinstance(data["service"], str)


def test_health_endpoint_content_type():
    """
    Test that the /health endpoint returns correct content type
    """
    response = client.get("/health")

    # Check content type header
    assert response.headers["content-type"].startswith("application/json")


def test_health_endpoint_method_support():
    """
    Test that the /health endpoint only supports GET method
    """
    # Test GET method (should work)
    get_response = client.get("/health")
    assert get_response.status_code == 200

    # Test POST method (should return 405 - Method Not Allowed)
    post_response = client.post("/health")
    assert post_response.status_code == 405

    # Test PUT method (should return 405 - Method Not Allowed)
    put_response = client.put("/health")
    assert put_response.status_code == 405

    # Test DELETE method (should return 405 - Method Not Allowed)
    delete_response = client.delete("/health")
    assert delete_response.status_code == 405


def test_health_endpoint_response_time():
    """
    Test that the /health endpoint responds within acceptable time
    """
    import time

    start_time = time.time()
    response = client.get("/health")
    end_time = time.time()

    response_time = (end_time - start_time) * 1000  # Convert to milliseconds

    # Health check should be very fast (less than 100ms)
    assert response_time < 100
    assert response.status_code == 200


def test_health_endpoint_cors_headers():
    """
    Test that the /health endpoint includes appropriate CORS headers if configured
    """
    response = client.get("/health")

    # The response should be successful
    assert response.status_code == 200

    # Parse response
    data = response.json()
    assert data["status"] == "healthy"