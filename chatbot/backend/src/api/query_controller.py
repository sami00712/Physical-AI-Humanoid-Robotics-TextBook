"""
Query controller for the RAG chatbot system
Handles API endpoints for general book content queries
"""
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel, Field, validator
import uuid
import re

from ..models.user_query import UserQueryModel
from ..models.response import ResponseModel
from ..services.rag_service import RAGService
from ..utils.logging_config import get_logger


logger = get_logger(__name__)


class GeneralQueryRequest(BaseModel):
    query: str = Field(..., min_length=10, max_length=1000, description="The question to ask about the book content")
    book_id: str = Field(..., min_length=1, max_length=255, description="The ID of the book to query")
    session_id: Optional[str] = Field(None, min_length=1, max_length=255, description="Optional session ID for tracking conversation context")

    @validator('query')
    def validate_query(cls, v):
        if not v or len(v.strip()) < 10:
            raise ValueError('Query must be at least 10 characters long')
        # Additional validation: check for potentially harmful content
        if re.search(r'<script|javascript:|on\w+\s*=', v, re.IGNORECASE):
            raise ValueError('Query contains potentially harmful content')
        return v.strip()

    @validator('book_id')
    def validate_book_id(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Book ID is required')
        # Basic validation for book ID format (alphanumeric, hyphens, underscores)
        if not re.match(r'^[a-zA-Z0-9_-]+$', v):
            raise ValueError('Book ID contains invalid characters')
        return v.strip()


class SelectedTextQueryRequest(BaseModel):
    query: str = Field(..., min_length=10, max_length=1000, description="The question to ask about the selected text")
    selected_text: str = Field(..., min_length=10, max_length=5000, description="The user-selected text to query about")
    book_id: str = Field(..., min_length=1, max_length=255, description="The ID of the book to query")
    session_id: Optional[str] = Field(None, min_length=1, max_length=255, description="Optional session ID for tracking conversation context")

    @validator('query')
    def validate_query(cls, v):
        if not v or len(v.strip()) < 10:
            raise ValueError('Query must be at least 10 characters long')
        # Additional validation: check for potentially harmful content
        if re.search(r'<script|javascript:|on\w+\s*=', v, re.IGNORECASE):
            raise ValueError('Query contains potentially harmful content')
        return v.strip()

    @validator('selected_text')
    def validate_selected_text(cls, v):
        if not v or len(v.strip()) < 10:
            raise ValueError('Selected text must be at least 10 characters long')
        # Additional validation: check for potentially harmful content
        if re.search(r'<script|javascript:|on\w+\s*=', v, re.IGNORECASE):
            raise ValueError('Selected text contains potentially harmful content')
        return v.strip()

    @validator('book_id')
    def validate_book_id(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Book ID is required')
        # Basic validation for book ID format (alphanumeric, hyphens, underscores)
        if not re.match(r'^[a-zA-Z0-9_-]+$', v):
            raise ValueError('Book ID contains invalid characters')
        return v.strip()


class QueryResponse(BaseModel):
    id: str
    answer: str
    confidence_score: float
    processing_time_ms: int
    sources: list


class QueryController:
    def __init__(self, db: Session):
        self.db = db
        self.rag_service = RAGService(db)

    def process_general_query(self, request: GeneralQueryRequest) -> QueryResponse:
        """
        Process a general query about book content
        """
        try:
            # Input validation is handled by Pydantic, but we'll add additional checks
            if not request.query or len(request.query.strip()) < 10:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Query must be at least 10 characters long"
                )

            if not request.book_id:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Book ID is required"
                )

            # Additional security check for potentially harmful content
            if self._contains_harmful_content(request.query):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Query contains potentially harmful content"
                )

            # Process the query using RAG service
            result = self.rag_service.query_book_content(
                query_text=request.query,
                book_id=request.book_id,
                session_id=request.session_id
            )

            # Create response object
            response = QueryResponse(
                id=str(uuid.uuid4()),
                answer=result["answer"],
                confidence_score=result["confidence_score"],
                processing_time_ms=result["processing_time_ms"],
                sources=result["sources"]
            )

            logger.info(f"Processed general query for book {request.book_id}, confidence: {result['confidence_score']}")
            return response

        except HTTPException:
            # Re-raise HTTP exceptions
            raise
        except ValueError as ve:
            logger.warning(f"Validation error in general query: {str(ve)}")
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(ve)
            )
        except Exception as e:
            logger.error(f"Error processing general query: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while processing your query"
            )

    def process_selected_text_query(self, request: SelectedTextQueryRequest) -> QueryResponse:
        """
        Process a query about user-selected text
        """
        try:
            # Input validation is handled by Pydantic, but we'll add additional checks
            if not request.query or len(request.query.strip()) < 10:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Query must be at least 10 characters long"
                )

            if not request.selected_text or len(request.selected_text.strip()) < 10:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Selected text must be at least 10 characters long"
                )

            if not request.book_id:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Book ID is required"
                )

            # Additional security check for potentially harmful content
            if self._contains_harmful_content(request.query) or self._contains_harmful_content(request.selected_text):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Query or selected text contains potentially harmful content"
                )

            # Process the query using RAG service
            result = self.rag_service.query_selected_text(
                query_text=request.query,
                selected_text=request.selected_text,
                book_id=request.book_id,
                session_id=request.session_id
            )

            # Create response object
            response = QueryResponse(
                id=str(uuid.uuid4()),
                answer=result["answer"],
                confidence_score=result["confidence_score"],
                processing_time_ms=result["processing_time_ms"],
                sources=result["sources"]
            )

            logger.info(f"Processed selected text query for book {request.book_id}, confidence: {result['confidence_score']}")
            return response

        except HTTPException:
            # Re-raise HTTP exceptions
            raise
        except ValueError as ve:
            logger.warning(f"Validation error in selected text query: {str(ve)}")
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(ve)
            )
        except Exception as e:
            logger.error(f"Error processing selected text query: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while processing your query"
            )

    def _contains_harmful_content(self, text: str) -> bool:
        """
        Check if text contains potentially harmful content
        """
        if not text:
            return False

        harmful_patterns = [
            r'<script',  # Script tags
            r'javascript:',  # JavaScript protocol
            r'on\w+\s*=',  # HTML event handlers
            r'eval\s*\(',  # eval function
            r'exec\s*\(',  # exec function
        ]

        text_lower = text.lower()
        for pattern in harmful_patterns:
            if re.search(pattern, text_lower):
                return True
        return False