"""
Response model for the RAG chatbot system
"""
from sqlalchemy.orm import Session
from ..database import SessionLocal
from .entities import ResponseDB, UserQueryDB
from typing import Optional, List
import uuid
from datetime import datetime

class ResponseModel:
    @staticmethod
    def create_response(db: Session, query_id: str, response_text: str,
                        confidence_score: Optional[float] = None,
                        retrieved_chunks: Optional[List[str]] = None,
                        processing_time: Optional[int] = None,
                        is_hallucinated: bool = False) -> ResponseDB:
        """
        Create a new response entry
        """
        db_response = ResponseDB(
            id=uuid.uuid4(),
            query_id=query_id,
            response_text=response_text,
            confidence_score=confidence_score,
            retrieved_chunks=retrieved_chunks or [],
            processing_time=processing_time,
            is_hallucinated=is_hallucinated
        )
        db.add(db_response)
        db.commit()
        db.refresh(db_response)
        return db_response

    @staticmethod
    def get_response_by_id(db: Session, response_id: str) -> Optional[ResponseDB]:
        """
        Retrieve a response by its ID
        """
        return db.query(ResponseDB).filter(ResponseDB.id == response_id).first()

    @staticmethod
    def get_response_by_query_id(db: Session, query_id: str) -> Optional[ResponseDB]:
        """
        Retrieve a response by its associated query ID
        """
        return db.query(ResponseDB).filter(ResponseDB.query_id == query_id).first()

    @staticmethod
    def get_responses_by_query_ids(db: Session, query_ids: List[str]) -> List[ResponseDB]:
        """
        Retrieve responses for multiple query IDs
        """
        return db.query(ResponseDB).filter(ResponseDB.query_id.in_(query_ids)).all()

    @staticmethod
    def get_responses_by_book(db: Session, book_id: str, limit: int = 100) -> List[ResponseDB]:
        """
        Retrieve responses for queries related to a specific book
        """
        return db.query(ResponseDB).join(
            UserQueryDB, ResponseDB.query_id == UserQueryDB.id
        ).filter(
            UserQueryDB.book_id == book_id
        ).order_by(
            ResponseDB.created_at.desc()
        ).limit(limit).all()

    @staticmethod
    def update_response(db: Session, response_id: str, **kwargs) -> Optional[ResponseDB]:
        """
        Update response
        """
        db_response = db.query(ResponseDB).filter(ResponseDB.id == response_id).first()
        if db_response:
            for key, value in kwargs.items():
                if hasattr(db_response, key):
                    setattr(db_response, key, value)
            db.commit()
            db.refresh(db_response)
        return db_response

    @staticmethod
    def delete_response(db: Session, response_id: str) -> bool:
        """
        Delete a response by its ID
        """
        db_response = db.query(ResponseDB).filter(ResponseDB.id == response_id).first()
        if db_response:
            db.delete(db_response)
            db.commit()
            return True
        return False