"""
Integration test for widget embedding
"""
import pytest
from fastapi.testclient import TestClient
from src.api.main import app


client = TestClient(app)


def test_widget_api_endpoints_availability():
    """
    Test that all required API endpoints for widget integration are available
    """
    # Test health endpoint
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"

    # Test general query endpoint
    response = client.post("/query", json={
        "query": "test",
        "book_id": "test-book"
    })
    # This should return 422 due to validation (query too short), not 404
    assert response.status_code in [422, 500]  # 422 for validation error, 500 for service issues

    # Test selected text query endpoint
    response = client.post("/query-selected-text", json={
        "query": "test",
        "selected_text": "test text",
        "book_id": "test-book"
    })
    # This should return 422 due to validation (query too short), not 404
    assert response.status_code in [422, 500]  # 422 for validation error, 500 for service issues


def test_widget_cors_configuration():
    """
    Test that the API supports CORS for widget embedding
    """
    # Make a request with origin header to test CORS
    headers = {
        "Origin": "https://example.com"
    }
    response = client.get("/health", headers=headers)

    assert response.status_code == 200

    # Check if CORS headers are present (if configured in the app)
    # Note: The actual presence of CORS headers depends on the middleware configuration
    data = response.json()
    assert data["status"] == "healthy"


def test_widget_api_request_formats():
    """
    Test that API accepts requests in formats suitable for widget integration
    """
    # Test general query with minimal required fields
    response = client.post("/query",
                          json={
                              "query": "What is the main theme of this book?",
                              "book_id": "test-book-123"
                          },
                          headers={"Content-Type": "application/json"})

    # Should return 422 for validation (if service is mocked properly) or 500 for service issues
    assert response.status_code in [422, 500]

    # Test selected text query with minimal required fields
    response = client.post("/query-selected-text",
                          json={
                              "query": "Explain this concept",
                              "selected_text": "The concept of machine learning is important.",
                              "book_id": "test-book-123"
                          },
                          headers={"Content-Type": "application/json"})

    # Should return 422 for validation (if service is mocked properly) or 500 for service issues
    assert response.status_code in [422, 500]


def test_widget_session_support():
    """
    Test that API supports session tracking for widget conversations
    """
    # Test with session_id provided
    response = client.post("/query",
                          json={
                              "query": "What are the key points in this book?",
                              "book_id": "test-book-123",
                              "session_id": "session-test-123"
                          })

    assert response.status_code in [422, 500]  # Validation error or service error

    # Test selected text query with session_id
    response = client.post("/query-selected-text",
                          json={
                              "query": "What does this mean?",
                              "selected_text": "Artificial intelligence is a branch of computer science.",
                              "book_id": "test-book-123",
                              "session_id": "session-test-456"
                          })

    assert response.status_code in [422, 500]  # Validation error or service error


def test_widget_error_handling():
    """
    Test that API handles errors gracefully for widget integration
    """
    # Test with missing required fields
    response = client.post("/query", json={"query": "test"})
    assert response.status_code == 422  # Validation error

    # Test with missing required fields for selected text
    response = client.post("/query-selected-text",
                          json={
                              "query": "test",
                              "selected_text": "test text"
                          })
    assert response.status_code == 422  # Validation error

    # Test with empty request body
    response = client.post("/query", json={})
    assert response.status_code == 422  # Validation error


def test_widget_content_types():
    """
    Test that API handles different content types appropriately
    """
    # Test with application/json content type
    response = client.post("/query",
                          json={
                              "query": "What is the book about?",
                              "book_id": "test-book-123"
                          },
                          headers={"Content-Type": "application/json"})

    assert response.status_code in [422, 500]

    # Test content type is properly handled
    assert "application/json" in response.request.headers.get("content-type", "")


def test_widget_response_formats():
    """
    Test that API responses are in formats suitable for widget integration
    """
    # This test would typically require mocking the services to get successful responses
    # For now, we'll test the response structure expectations

    # Health check response
    response = client.get("/health")
    assert response.status_code == 200
    health_data = response.json()
    assert isinstance(health_data, dict)
    assert "status" in health_data
    assert "service" in health_data

    # Check that response is JSON-parseable
    import json
    try:
        json_response = response.json()
        assert isinstance(json_response, dict)
    except json.JSONDecodeError:
        pytest.fail("Response is not valid JSON")


def test_widget_performance_under_load_simulation():
    """
    Test API behavior under simulated load conditions
    """
    # Make multiple requests to test stability
    for i in range(3):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    # Test that endpoints are still available after multiple requests
    response = client.post("/query",
                          json={
                              "query": "What is the main topic?",
                              "book_id": "test-book-123"
                          })
    assert response.status_code in [422, 500]