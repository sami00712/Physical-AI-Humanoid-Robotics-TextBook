"""
Contract test for /query endpoint
"""
import pytest
import requests
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient
from src.api.main import app
from src.models.entities import GeneralQueryRequest

client = TestClient(app)

def test_query_endpoint_contract():
    """
    Test that the /query endpoint follows the expected contract
    """
    # Test valid request
    payload = {
        "query": "What is the main theme of this book?",
        "book_id": "test-book-id-123"
    }

    # Since we're testing the contract, we'll mock the actual processing
    with patch('src.services.rag_service.RAGService') as mock_rag_service:
        mock_instance = Mock()
        mock_instance.query_book_content.return_value = {
            "answer": "The main theme is artificial intelligence.",
            "confidence_score": 0.85,
            "processing_time_ms": 1200,
            "sources": ["chunk-1", "chunk-2"]
        }
        mock_rag_service.return_value = mock_instance

        response = client.post("/query", json=payload)

        # Check status code
        assert response.status_code == 200

        # Check response structure
        data = response.json()
        assert "id" in data
        assert "answer" in data
        assert "confidence_score" in data
        assert "processing_time_ms" in data
        assert "sources" in data

        # Check data types
        assert isinstance(data["id"], str)
        assert isinstance(data["answer"], str)
        assert isinstance(data["confidence_score"], float) or isinstance(data["confidence_score"], int)
        assert isinstance(data["processing_time_ms"], int)
        assert isinstance(data["sources"], list)

def test_query_endpoint_invalid_request():
    """
    Test that the /query endpoint handles invalid requests properly
    """
    # Test missing required fields
    payload = {
        "query": "What is the main theme?"  # Missing book_id
    }

    response = client.post("/query", json=payload)

    # Should return 422 for validation error
    assert response.status_code == 422

def test_query_endpoint_empty_query():
    """
    Test that the /query endpoint handles empty queries
    """
    # Test with query that's too short
    payload = {
        "query": "Hi",  # Too short
        "book_id": "test-book-id-123"
    }

    response = client.post("/query", json=payload)

    # Should return 422 for validation error
    assert response.status_code == 422

def test_query_endpoint_long_query():
    """
    Test that the /query endpoint handles long queries
    """
    # Test with query that's too long
    payload = {
        "query": "A" * 1001,  # Too long
        "book_id": "test-book-id-123"
    }

    response = client.post("/query", json=payload)

    # Should return 422 for validation error
    assert response.status_code == 422