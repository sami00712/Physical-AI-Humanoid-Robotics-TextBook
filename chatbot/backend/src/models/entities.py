"""
Base data models for the RAG chatbot system
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, UUID, Float, ARRAY, Boolean
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import uuid
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime

# SQLAlchemy models for database
Base = declarative_base()

class BookContentDB(Base):
    __tablename__ = "books"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), nullable=False)
    author = Column(String(255), nullable=False)
    content = Column(Text)
    metadata = Column(Text)  # JSON stored as text
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

class ContentChunkDB(Base):
    __tablename__ = "content_chunks"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    book_id = Column(PG_UUID(as_uuid=True), nullable=False)
    content = Column(Text, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    semantic_boundary = Column(String(50))
    embedding_id = Column(String(255))  # Reference to Qdrant ID
    metadata = Column(Text)  # JSON stored as text
    created_at = Column(DateTime, default=func.now())

class UserQueryDB(Base):
    __tablename__ = "queries"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    query_text = Column(Text, nullable=False)
    query_type = Column(String(20), nullable=False)  # 'general' or 'selected_text'
    selected_text = Column(Text)  # Optional: for selected text queries
    book_id = Column(PG_UUID(as_uuid=True), nullable=False)
    session_id = Column(String(255))
    created_at = Column(DateTime, default=func.now())

class ResponseDB(Base):
    __tablename__ = "responses"

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    query_id = Column(PG_UUID(as_uuid=True), unique=True, nullable=False)  # Foreign key to queries table
    response_text = Column(Text, nullable=False)
    confidence_score = Column(Float)
    retrieved_chunks = Column(ARRAY(PG_UUID(as_uuid=True)))  # Array of chunk IDs
    processing_time = Column(Integer)  # in milliseconds
    is_hallucinated = Column(Boolean, default=False)
    created_at = Column(DateTime, default=func.now())

# Pydantic models for API
class BookContent(BaseModel):
    id: Optional[str] = None
    title: str
    author: str
    content: Optional[str] = None
    metadata: Optional[dict] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class ContentChunk(BaseModel):
    id: Optional[str] = None
    book_id: str
    content: str
    chunk_index: int
    semantic_boundary: Optional[str] = None
    embedding_id: Optional[str] = None
    metadata: Optional[dict] = None
    created_at: Optional[datetime] = None

class UserQuery(BaseModel):
    id: Optional[str] = None
    query_text: str
    query_type: str  # 'general' or 'selected_text'
    selected_text: Optional[str] = None
    book_id: str
    session_id: Optional[str] = None
    created_at: Optional[datetime] = None

class Response(BaseModel):
    id: Optional[str] = None
    query_id: str
    response_text: str
    confidence_score: Optional[float] = None
    retrieved_chunks: Optional[List[str]] = []
    processing_time: Optional[int] = None  # in milliseconds
    is_hallucinated: Optional[bool] = False
    created_at: Optional[datetime] = None

# API Request/Response models
class GeneralQueryRequest(BaseModel):
    query: str = Field(..., min_length=10, max_length=1000)
    book_id: str
    session_id: Optional[str] = None

class SelectedTextQueryRequest(BaseModel):
    query: str = Field(..., min_length=10, max_length=1000)
    selected_text: str = Field(..., min_length=10, max_length=5000)
    book_id: str
    session_id: Optional[str] = None

class QueryResponse(BaseModel):
    id: str
    answer: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    processing_time_ms: int
    sources: Optional[List[str]] = []

class ErrorResponse(BaseModel):
    error: str
    message: str
    details: Optional[dict] = None