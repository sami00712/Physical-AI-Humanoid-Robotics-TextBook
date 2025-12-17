"""
Selected Text RAG service for the chatbot
Handles queries specifically about user-selected text
"""
from sqlalchemy.orm import Session
from typing import Optional, List, Dict
import logging
import time
from ..utils.cohere_client import CohereClient
from ..utils.qdrant_client import QdrantManager
from ..models.user_query import UserQueryModel
from ..models.response import ResponseModel
from ..utils.logging_config import get_logger
from ..utils.performance_monitor import monitor_rag_operation, monitor_external_call, monitor_db_operation


logger = get_logger(__name__)


class SelectedTextRAGService:
    def __init__(self, db: Session):
        self.db = db
        self.cohere_client = CohereClient()

    @monitor_rag_operation("selected_text_query_selected_text")
    def query_selected_text(self, query_text: str, selected_text: str, book_id: str, session_id: Optional[str] = None) -> Dict:
        """
        Process a query specifically about user-selected text
        This service ensures responses are based ONLY on the provided selected text,
        without retrieving additional context from the vector database.
        """
        start_time = time.time()

        try:
            # Create user query record
            with monitor_db_operation("create_user_query_selected_text_service"):
                user_query = UserQueryModel.create_query(
                    self.db,
                    query_text=query_text,
                    query_type="selected_text",
                    book_id=book_id,
                    selected_text=selected_text,
                    session_id=session_id
                )

            # For selected text queries, we use only the selected text as context
            # Generate response using Cohere with selected text as context
            with monitor_external_call("cohere_generate_response_selected_text_service"):
                response_text = self.cohere_client.generate_response(query_text, selected_text)

            # Calculate confidence score (for selected text, we can be more confident if we have the text)
            # Confidence based on length and relevance of selected text
            text_length_score = min(1.0, len(selected_text) / 1000)
            response_quality_score = len(response_text) / 50 if len(response_text) > 0 else 0.1
            confidence_score = min(1.0, (text_length_score * 0.7) + (response_quality_score * 0.3))

            # Calculate processing time
            processing_time = int((time.time() - start_time) * 1000)  # Convert to milliseconds

            # Create response record
            with monitor_db_operation("create_response_selected_text_service"):
                response = ResponseModel.create_response(
                    self.db,
                    query_id=str(user_query.id),
                    response_text=response_text,
                    confidence_score=confidence_score,
                    retrieved_chunks=[],  # No chunks retrieved for selected text queries
                    processing_time=processing_time
                )

            logger.info(f"Processed selected text query for book {book_id}, processing time: {processing_time}ms")

            return {
                "answer": response_text,
                "confidence_score": confidence_score,
                "processing_time_ms": processing_time,
                "sources": []  # No sources for selected text queries
            }

        except Exception as e:
            logger.error(f"Error processing selected text query: {str(e)}")
            processing_time = int((time.time() - start_time) * 1000)
            return {
                "answer": "Sorry, I encountered an error processing your query. Please try again.",
                "confidence_score": 0.0,
                "processing_time_ms": processing_time,
                "sources": []
            }

    def validate_selected_text_query(self, query_text: str, selected_text: str) -> bool:
        """
        Validate that the query and selected text are appropriate for processing
        """
        if not query_text or len(query_text.strip()) < 10:
            logger.warning("Query text is too short for selected text query")
            return False

        if not selected_text or len(selected_text.strip()) < 10:
            logger.warning("Selected text is too short for selected text query")
            return False

        if len(query_text) > 1000:
            logger.warning("Query text is too long for selected text query")
            return False

        if len(selected_text) > 5000:
            logger.warning("Selected text is too long for selected text query")
            return False

        return True

    def calculate_context_relevance(self, query: str, context: str) -> float:
        """
        Calculate how relevant the selected text is to the query
        This helps determine if the query can be answered from the provided context
        """
        # Simple keyword matching approach
        query_words = set(query.lower().split())
        context_words = set(context.lower().split())

        if not query_words:
            return 0.0

        # Calculate overlap between query and context
        overlap = len(query_words.intersection(context_words))
        relevance_score = overlap / len(query_words)

        # Ensure score is between 0 and 1
        return min(1.0, relevance_score)

    @monitor_rag_operation("selected_text_process_with_fallback")
    def process_with_fallback(self, query_text: str, selected_text: str, book_id: str, session_id: Optional[str] = None) -> Dict:
        """
        Process selected text query with fallback options if direct processing fails
        """
        start_time = time.time()

        try:
            # First, validate the inputs
            if not self.validate_selected_text_query(query_text, selected_text):
                return {
                    "answer": "Query or selected text does not meet requirements. Please ensure both are at least 10 characters long.",
                    "confidence_score": 0.2,
                    "processing_time_ms": int((time.time() - start_time) * 1000),
                    "sources": []
                }

            # Calculate context relevance
            with monitor_rag_operation("calculate_context_relevance"):
                relevance_score = self.calculate_context_relevance(query_text, selected_text)

            if relevance_score < 0.1:  # Very low relevance
                return {
                    "answer": "The selected text doesn't seem to contain information relevant to your question. Please select different text or ask a more general question.",
                    "confidence_score": 0.3,
                    "processing_time_ms": int((time.time() - start_time) * 1000),
                    "sources": []
                }

            # Create user query record
            with monitor_db_operation("create_user_query_fallback"):
                user_query = UserQueryModel.create_query(
                    self.db,
                    query_text=query_text,
                    query_type="selected_text",
                    book_id=book_id,
                    selected_text=selected_text,
                    session_id=session_id
                )

            # Generate response using Cohere with selected text as context
            with monitor_external_call("cohere_generate_response_fallback"):
                response_text = self.cohere_client.generate_response(query_text, selected_text)

            # Calculate confidence score based on relevance and response quality
            text_length_score = min(1.0, len(selected_text) / 1000)
            response_quality_score = len(response_text) / 50 if len(response_text) > 0 else 0.1
            confidence_score = min(1.0, (relevance_score * 0.4) + (text_length_score * 0.4) + (response_quality_score * 0.2))

            # Calculate processing time
            processing_time = int((time.time() - start_time) * 1000)

            # Create response record
            with monitor_db_operation("create_response_fallback"):
                response = ResponseModel.create_response(
                    self.db,
                    query_id=str(user_query.id),
                    response_text=response_text,
                    confidence_score=confidence_score,
                    retrieved_chunks=[],
                    processing_time=processing_time
                )

            logger.info(f"Processed selected text query with fallback for book {book_id}, "
                       f"relevance: {relevance_score:.2f}, confidence: {confidence_score:.2f}")

            return {
                "answer": response_text,
                "confidence_score": confidence_score,
                "processing_time_ms": processing_time,
                "sources": []
            }

        except Exception as e:
            logger.error(f"Error in selected text query with fallback: {str(e)}")
            processing_time = int((time.time() - start_time) * 1000)
            return {
                "answer": "Sorry, I encountered an error processing your query. Please try again.",
                "confidence_score": 0.0,
                "processing_time_ms": processing_time,
                "sources": []
            }