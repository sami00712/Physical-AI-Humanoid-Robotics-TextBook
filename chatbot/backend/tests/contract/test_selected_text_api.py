"""
Contract test for /query-selected-text endpoint
"""
import pytest
import requests
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient
from src.api.main import app
from src.models.entities import SelectedTextQueryRequest


client = TestClient(app)


def test_selected_text_query_endpoint_contract():
    """
    Test that the /query-selected-text endpoint follows the expected contract
    """
    # Test valid request
    payload = {
        "query": "Explain this concept in simpler terms",
        "selected_text": "The complex concept described in this section...",
        "book_id": "test-book-id-123"
    }

    # Since we're testing the contract, we'll mock the actual processing
    with patch('src.services.rag_service.RAGService') as mock_rag_service:
        mock_instance = Mock()
        mock_instance.query_selected_text.return_value = {
            "answer": "The concept means that artificial intelligence systems can learn from examples.",
            "confidence_score": 0.88,
            "processing_time_ms": 950,
            "sources": []  # No sources for selected text queries
        }
        mock_rag_service.return_value = mock_instance

        response = client.post("/query-selected-text", json=payload)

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


def test_selected_text_query_endpoint_invalid_request():
    """
    Test that the /query-selected-text endpoint handles invalid requests properly
    """
    # Test missing required fields
    payload = {
        "query": "Explain this concept",  # Missing selected_text and book_id
    }

    response = client.post("/query-selected-text", json=payload)

    # Should return 422 for validation error
    assert response.status_code == 422


def test_selected_text_query_endpoint_short_query():
    """
    Test that the /query-selected-text endpoint handles short queries
    """
    # Test with query that's too short
    payload = {
        "query": "Hi",  # Too short
        "selected_text": "Some text content here",
        "book_id": "test-book-id-123"
    }

    response = client.post("/query-selected-text", json=payload)

    # Should return 422 for validation error
    assert response.status_code == 422


def test_selected_text_query_endpoint_short_selected_text():
    """
    Test that the /query-selected-text endpoint handles short selected text
    """
    # Test with selected text that's too short
    payload = {
        "query": "Explain this concept",
        "selected_text": "Hi",  # Too short
        "book_id": "test-book-id-123"
    }

    response = client.post("/query-selected-text", json=payload)

    # Should return 422 for validation error
    assert response.status_code == 422


def test_selected_text_query_endpoint_long_content():
    """
    Test that the /query-selected-text endpoint handles long content
    """
    # Test with very long content
    payload = {
        "query": "A" * 1000,  # Maximum length query
        "selected_text": "B" * 5000,  # Maximum length selected text
        "book_id": "test-book-id-123"
    }

    # Since we're testing with mocked service, it should pass validation
    with patch('src.services.rag_service.RAGService') as mock_rag_service:
        mock_instance = Mock()
        mock_instance.query_selected_text.return_value = {
            "answer": "Processed long content successfully",
            "confidence_score": 0.75,
            "processing_time_ms": 1500,
            "sources": []
        }
        mock_rag_service.return_value = mock_instance

        response = client.post("/query-selected-text", json=payload)

        # Should return 200 if validation passes
        assert response.status_code == 200