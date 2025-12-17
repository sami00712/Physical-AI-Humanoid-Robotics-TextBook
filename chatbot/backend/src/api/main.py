"""
Main FastAPI application for the RAG chatbot system
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from sqlalchemy.orm import Session
import os
import logging

from .database import SessionLocal
from .query_controller import QueryController, GeneralQueryRequest
from .selected_text_query_controller import SelectedTextQueryController, SelectedTextQueryRequest
from ..utils.logging_config import setup_logging
from ..utils.config import get_settings


# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)


# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

# Load settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title="RAG Chatbot API",
    description="API for Retrieval-Augmented Generation chatbot for published books",
    version="1.0.0"
)

# Set up rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # Expose headers for client-side access to custom headers
    expose_headers=["Access-Control-Allow-Origin"]
)

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def read_root():
    """
    Root endpoint to check if the API is running
    """
    return {"message": "RAG Chatbot API is running", "version": "1.0.0"}


@app.get("/health")
def health_check():
    """
    Health check endpoint
    """
    return {"status": "healthy", "service": "RAG Chatbot API"}


def _build_response(response_obj):
    """
    Helper function to build API response in consistent format
    """
    return {
        "id": response_obj.id,
        "answer": response_obj.answer,
        "confidence_score": response_obj.confidence_score,
        "processing_time_ms": response_obj.processing_time_ms,
        "sources": response_obj.sources
    }


@app.post("/query", response_model=dict)
@limiter.limit("10/minute")
def query_book_content(request: GeneralQueryRequest, db: Session = Depends(get_db)):
    """
    Endpoint for general queries about book content
    """
    logger.info(f"Received general query request for book {request.book_id}")

    try:
        controller = QueryController(db)
        response = controller.process_general_query(request)

        result = _build_response(response)

        logger.info(f"General query processed successfully for book {request.book_id}, "
                   f"confidence: {response.confidence_score}, processing_time: {response.processing_time_ms}ms")
        return result

    except HTTPException as http_exc:
        logger.warning(f"HTTP error in general query for book {request.book_id}: {http_exc.detail}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error in general query endpoint for book {request.book_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while processing your query"
        )


@app.post("/query-selected-text", response_model=dict)
@limiter.limit("10/minute")
def query_selected_text(request: SelectedTextQueryRequest, db: Session = Depends(get_db)):
    """
    Endpoint for queries about user-selected text
    """
    logger.info(f"Received selected text query request for book {request.book_id}")

    try:
        controller = SelectedTextQueryController(db)
        response = controller.process_selected_text_query(request)

        result = _build_response(response)

        logger.info(f"Selected text query processed successfully for book {request.book_id}, "
                   f"confidence: {response.confidence_score}, processing_time: {response.processing_time_ms}ms")
        return result

    except HTTPException as http_exc:
        logger.warning(f"HTTP error in selected text query for book {request.book_id}: {http_exc.detail}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error in selected text query endpoint for book {request.book_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred while processing your query"
        )


# Additional endpoints can be added here as needed
# For example, endpoints for book management, ingestion status, etc.