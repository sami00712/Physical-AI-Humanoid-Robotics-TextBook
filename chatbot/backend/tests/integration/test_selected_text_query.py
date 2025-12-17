"""
Integration test for selected text query user journey
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.api.main import app
from src.models.database import Base
from src.models.entities import BookContentDB, ContentChunkDB, UserQueryDB, ResponseDB


# Set up test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_selected_text.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_test_db():
    """Create test database tables"""
    Base.metadata.create_all(bind=engine)


def get_test_db():
    """Get test database session"""
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="module")
def test_client():
    """Create test client with test database"""
    create_test_db()
    client = TestClient(app)
    yield client


def test_selected_text_query_user_journey(test_client):
    """
    Integration test for the complete selected text query user journey
    """
    # Mock external services (Cohere, Qdrant)
    with patch('src.services.rag_service.CohereClient') as mock_cohere, \
         patch('src.services.rag_service.QdrantManager') as mock_qdrant, \
         patch('src.services.rag_service.RAGService._calculate_confidence_score') as mock_calc_confidence:

        # Setup mock returns
        mock_cohere_instance = Mock()
        mock_cohere_instance.embed_text.return_value = [[0.1, 0.2, 0.3]]
        mock_cohere_instance.generate_response.return_value = "The selected text explains that artificial intelligence systems can learn from examples."
        mock_cohere.return_value = mock_cohere_instance

        mock_qdrant_instance = Mock()
        mock_qdrant_instance.search_chunks.return_value = []
        mock_qdrant_instance.get_chunk_by_id.return_value = None
        mock_qdrant.return_value = mock_qdrant_instance

        mock_calc_confidence.return_value = 0.85

        # Test payload for selected text query
        payload = {
            "query": "Can you explain this concept in simpler terms?",
            "selected_text": "Artificial intelligence systems can learn from examples, adapt to new situations, and make decisions based on patterns they've identified.",
            "book_id": "test-book-123",
            "session_id": "test-session-456"
        }

        # Make the API request
        response = test_client.post("/query-selected-text", json=payload)

        # Assertions
        assert response.status_code == 200

        # Parse response
        data = response.json()
        assert "id" in data
        assert "answer" in data
        assert "confidence_score" in data
        assert "processing_time_ms" in data
        assert "sources" in data

        # Check that the response has the expected content
        assert "artificial intelligence" in data["answer"].lower()
        assert isinstance(data["confidence_score"], (int, float))
        assert 0.0 <= data["confidence_score"] <= 1.0
        assert isinstance(data["processing_time_ms"], int)
        assert data["processing_time_ms"] > 0
        assert isinstance(data["sources"], list)

        # Verify that external services were called appropriately
        mock_cohere_instance.generate_response.assert_called_once()
        # For selected text queries, Cohere should be called with the query and selected text as context
        args, kwargs = mock_cohere_instance.generate_response.call_args
        assert payload["query"] in args[0]  # query should be first argument
        assert payload["selected_text"] in args[1]  # selected text should be context (second argument)


def test_selected_text_query_without_session_id(test_client):
    """
    Test selected text query without providing a session ID
    """
    with patch('src.services.rag_service.CohereClient') as mock_cohere, \
         patch('src.services.rag_service.QdrantManager') as mock_qdrant, \
         patch('src.services.rag_service.RAGService._calculate_confidence_score') as mock_calc_confidence:

        mock_cohere_instance = Mock()
        mock_cohere_instance.embed_text.return_value = [[0.1, 0.2, 0.3]]
        mock_cohere_instance.generate_response.return_value = "The concept is explained in the selected text."
        mock_cohere.return_value = mock_cohere_instance

        mock_qdrant_instance = Mock()
        mock_qdrant_instance.search_chunks.return_value = []
        mock_qdrant_instance.get_chunk_by_id.return_value = None
        mock_qdrant.return_value = mock_qdrant_instance

        mock_calc_confidence.return_value = 0.90

        payload = {
            "query": "What does this mean?",
            "selected_text": "This is the selected text that the user wants to ask about.",
            "book_id": "test-book-123"
            # No session_id provided
        }

        response = test_client.post("/query-selected-text", json=payload)

        assert response.status_code == 200

        data = response.json()
        assert "answer" in data
        assert len(data["answer"]) > 0


def test_selected_text_query_error_handling(test_client):
    """
    Test error handling in selected text query journey
    """
    with patch('src.services.rag_service.CohereClient') as mock_cohere, \
         patch('src.services.rag_service.QdrantManager') as mock_qdrant:

        # Make the service raise an exception
        mock_cohere_instance = Mock()
        mock_cohere_instance.embed_text.return_value = [[0.1, 0.2, 0.3]]
        mock_cohere_instance.generate_response.side_effect = Exception("API Error")
        mock_cohere.return_value = mock_cohere_instance

        mock_qdrant_instance = Mock()
        mock_qdrant_instance.search_chunks.return_value = []
        mock_qdrant_instance.get_chunk_by_id.return_value = None
        mock_qdrant.return_value = mock_qdrant_instance

        payload = {
            "query": "What does this mean?",
            "selected_text": "This is the selected text that the user wants to ask about.",
            "book_id": "test-book-123"
        }

        response = test_client.post("/query-selected-text", json=payload)

        # Should return 500 error due to the exception
        assert response.status_code == 500

        data = response.json()
        assert "detail" in data


def test_selected_text_query_validation_errors(test_client):
    """
    Test validation errors in selected text query journey
    """
    # Test with query that's too short
    payload_short_query = {
        "query": "Hi",  # Too short
        "selected_text": "This is the selected text that the user wants to ask about.",
        "book_id": "test-book-123"
    }

    response_short_query = test_client.post("/query-selected-text", json=payload_short_query)
    assert response_short_query.status_code == 422

    # Test with selected text that's too short
    payload_short_text = {
        "query": "What does this mean?",
        "selected_text": "Hi",  # Too short
        "book_id": "test-book-123"
    }

    response_short_text = test_client.post("/query-selected-text", json=payload_short_text)
    assert response_short_text.status_code == 422

    # Test with missing book_id
    payload_no_book = {
        "query": "What does this mean?",
        "selected_text": "This is the selected text that the user wants to ask about.",
        # Missing book_id
    }

    response_no_book = test_client.post("/query-selected-text", json=payload_no_book)
    assert response_no_book.status_code == 422