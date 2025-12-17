"""
Integration test for general book query user journey
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, MagicMock
from src.api.main import app
from src.models.entities import GeneralQueryRequest

client = TestClient(app)

def test_general_book_query_journey():
    """
    Test the complete user journey for general book content queries
    """
    # Mock the services that would be involved in the query process
    with patch('src.services.book_service.BookService') as mock_book_service, \
         patch('src.services.rag_service.RAGService') as mock_rag_service:

        # Mock book service to return a valid book
        mock_book_instance = Mock()
        mock_book_instance.get_book_by_id.return_value = {
            "id": "test-book-id-123",
            "title": "Test Book",
            "author": "Test Author"
        }
        mock_book_service.return_value = mock_book_instance

        # Mock RAG service to return a response
        mock_rag_instance = Mock()
        mock_rag_instance.query_book_content.return_value = {
            "answer": "The main theme of this book is artificial intelligence and robotics.",
            "confidence_score": 0.85,
            "processing_time_ms": 1200,
            "sources": ["chunk-1", "chunk-2", "chunk-3"]
        }
        mock_rag_service.return_value = mock_rag_instance

        # Make the request
        payload = {
            "query": "What are the main themes in this book?",
            "book_id": "test-book-id-123"
        }

        response = client.post("/query", json=payload)

        # Verify the response
        assert response.status_code == 200
        data = response.json()

        # Verify response structure
        assert "id" in data
        assert "answer" in data
        assert "confidence_score" in data
        assert "processing_time_ms" in data
        assert "sources" in data

        # Verify content
        assert "artificial intelligence" in data["answer"].lower()
        assert 0.0 <= data["confidence_score"] <= 1.0
        assert data["processing_time_ms"] > 0
        assert isinstance(data["sources"], list)

def test_general_query_book_not_found():
    """
    Test the journey when the book doesn't exist
    """
    with patch('src.services.book_service.BookService') as mock_book_service:
        # Mock book service to return None (book not found)
        mock_book_instance = Mock()
        mock_book_instance.get_book_by_id.return_value = None
        mock_book_service.return_value = mock_book_instance

        payload = {
            "query": "What are the main themes in this book?",
            "book_id": "non-existent-book-id"
        }

        response = client.post("/query", json=payload)

        # Should return 404 or 400 for book not found
        assert response.status_code in [400, 404]

def test_general_query_no_content_match():
    """
    Test the journey when no relevant content is found
    """
    with patch('src.services.book_service.BookService') as mock_book_service, \
         patch('src.services.rag_service.RAGService') as mock_rag_service:

        # Mock book service to return a valid book
        mock_book_instance = Mock()
        mock_book_instance.get_book_by_id.return_value = {
            "id": "test-book-id-123",
            "title": "Test Book",
            "author": "Test Author"
        }
        mock_book_service.return_value = mock_book_instance

        # Mock RAG service to return no relevant content
        mock_rag_instance = Mock()
        mock_rag_instance.query_book_content.return_value = {
            "answer": "I couldn't find relevant information in the book to answer your question.",
            "confidence_score": 0.2,
            "processing_time_ms": 800,
            "sources": []
        }
        mock_rag_service.return_value = mock_rag_instance

        payload = {
            "query": "What is the author's favorite color?",
            "book_id": "test-book-id-123"
        }

        response = client.post("/query", json=payload)

        # Should still return 200 but with appropriate response
        assert response.status_code == 200
        data = response.json()

        assert "id" in data
        assert "couldn't find relevant information" in data["answer"].lower()
        assert 0.0 <= data["confidence_score"] <= 1.0