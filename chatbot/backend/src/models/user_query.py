"""
User query model for the RAG chatbot system
"""
from sqlalchemy.orm import Session
from ..database import SessionLocal
from .entities import UserQueryDB
from typing import Optional, List
import uuid
from datetime import datetime

class UserQueryModel:
    @staticmethod
    def create_query(db: Session, query_text: str, query_type: str, book_id: str,
                     selected_text: Optional[str] = None, session_id: Optional[str] = None) -> UserQueryDB:
        """
        Create a new user query entry
        """
        db_query = UserQueryDB(
            id=uuid.uuid4(),
            query_text=query_text,
            query_type=query_type,  # 'general' or 'selected_text'
            selected_text=selected_text,
            book_id=book_id,
            session_id=session_id
        )
        db.add(db_query)
        db.commit()
        db.refresh(db_query)
        return db_query

    @staticmethod
    def get_query_by_id(db: Session, query_id: str) -> Optional[UserQueryDB]:
        """
        Retrieve a query by its ID
        """
        return db.query(UserQueryDB).filter(UserQueryDB.id == query_id).first()

    @staticmethod
    def get_queries_by_book(db: Session, book_id: str, limit: int = 100) -> List[UserQueryDB]:
        """
        Retrieve queries for a specific book
        """
        return db.query(UserQueryDB).filter(UserQueryDB.book_id == book_id).order_by(
            UserQueryDB.created_at.desc()
        ).limit(limit).all()

    @staticmethod
    def get_queries_by_session(db: Session, session_id: str, limit: int = 50) -> List[UserQueryDB]:
        """
        Retrieve queries for a specific session
        """
        return db.query(UserQueryDB).filter(UserQueryDB.session_id == session_id).order_by(
            UserQueryDB.created_at.desc()
        ).limit(limit).all()

    @staticmethod
    def get_queries_by_type(db: Session, query_type: str, limit: int = 100) -> List[UserQueryDB]:
        """
        Retrieve queries of a specific type
        """
        return db.query(UserQueryDB).filter(UserQueryDB.query_type == query_type).order_by(
            UserQueryDB.created_at.desc()
        ).limit(limit).all()

    @staticmethod
    def update_query(db: Session, query_id: str, **kwargs) -> Optional[UserQueryDB]:
        """
        Update user query
        """
        db_query = db.query(UserQueryDB).filter(UserQueryDB.id == query_id).first()
        if db_query:
            for key, value in kwargs.items():
                if hasattr(db_query, key):
                    setattr(db_query, key, value)
            db.commit()
            db.refresh(db_query)
        return db_query

    @staticmethod
    def delete_query(db: Session, query_id: str) -> bool:
        """
        Delete a query by its ID
        """
        db_query = db.query(UserQueryDB).filter(UserQueryDB.id == query_id).first()
        if db_query:
            db.delete(db_query)
            db.commit()
            return True
        return False