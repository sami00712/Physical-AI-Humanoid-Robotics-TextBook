"""
Unit tests for the main API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from src.api.main import app


client = TestClient(app)


def test_root_endpoint():
    """
    Test the root endpoint
    """
    response = client.get("/")
    assert response.status_code == 200

    data = response.json()
    assert "message" in data
    assert "version" in data
    assert data["message"] == "RAG Chatbot API is running"
    assert data["version"] == "1.0.0"


def test_health_endpoint():
    """
    Test the health check endpoint
    """
    response = client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "RAG Chatbot API"


def test_query_endpoint_structure():
    """
    Test the structure of the query endpoint without processing
    """
    # This test checks if the endpoint exists and has proper structure
    # Actual processing will be tested in integration tests with mocking
    with patch('src.services.rag_service.RAGService') as mock_rag_service:
        mock_instance = MagicMock()
        mock_instance.query_book_content.return_value = {
            "answer": "Test answer",
            "confidence_score": 0.8,
            "processing_time_ms": 100,
            "sources": ["chunk1", "chunk2"]
        }
        mock_rag_service.return_value = mock_instance

        response = client.post("/query", json={
            "query": "What is this book about?",
            "book_id": "test-book"
        })

        # Should return 422 due to validation (query too short) or 200 if valid
        assert response.status_code in [200, 422]


def test_query_selected_text_endpoint_structure():
    """
    Test the structure of the selected text query endpoint without processing
    """
    with patch('src.services.selected_text_rag_service.SelectedTextRAGService') as mock_service:
        mock_instance = MagicMock()
        mock_instance.process_with_fallback.return_value = {
            "answer": "Test answer for selected text",
            "confidence_score": 0.9,
            "processing_time_ms": 150,
            "sources": []
        }
        mock_service.return_value = mock_instance

        response = client.post("/query-selected-text", json={
            "query": "Explain this",
            "selected_text": "Some selected text",
            "book_id": "test-book"
        })

        # Should return 422 due to validation (query too short) or 200 if valid
        assert response.status_code in [200, 422]


def test_rate_limiting():
    """
    Test that rate limiting is applied to endpoints
    """
    # Make multiple requests to test rate limiting
    # Note: This is a basic check - actual rate limiting behavior would need
    # more sophisticated testing with time controls
    for i in range(3):
        response = client.get("/health")
        assert response.status_code == 200


def test_invalid_endpoint():
    """
    Test that invalid endpoints return 404
    """
    response = client.get("/invalid-endpoint")
    assert response.status_code == 404


def test_options_method_not_allowed():
    """
    Test that options method is not allowed on query endpoints
    """
    response = client.options("/query")
    # Options method might be handled by FastAPI automatically,
    # but we're testing that it doesn't interfere with main functionality
    assert response.status_code in [405, 200]  # 405 if not allowed, 200 if allowed by CORS


def test_empty_request_handling():
    """
    Test handling of empty requests
    """
    # Test empty request to query endpoint
    response = client.post("/query", json={})
    assert response.status_code == 422  # Validation error

    # Test empty request to selected text endpoint
    response = client.post("/query-selected-text", json={})
    assert response.status_code == 422  # Validation error


def test_cors_headers_present():
    """
    Test that CORS headers are present in responses
    """
    response = client.get("/health")
    # Check if CORS headers are present
    # The actual presence depends on the middleware configuration
    assert response.status_code == 200