"""
Book content model for the RAG chatbot system
"""
from sqlalchemy.orm import Session
from ..database import SessionLocal
from .entities import BookContentDB
from typing import Optional
import uuid
from datetime import datetime

class BookContentModel:
    @staticmethod
    def create_book(db: Session, title: str, author: str, content: Optional[str] = None, metadata: Optional[dict] = None) -> BookContentDB:
        """
        Create a new book content entry
        """
        db_book = BookContentDB(
            id=uuid.uuid4(),
            title=title,
            author=author,
            content=content,
            metadata=str(metadata) if metadata else None
        )
        db.add(db_book)
        db.commit()
        db.refresh(db_book)
        return db_book

    @staticmethod
    def get_book_by_id(db: Session, book_id: str) -> Optional[BookContentDB]:
        """
        Retrieve a book by its ID
        """
        return db.query(BookContentDB).filter(BookContentDB.id == book_id).first()

    @staticmethod
    def get_book_by_title_author(db: Session, title: str, author: str) -> Optional[BookContentDB]:
        """
        Retrieve a book by its title and author
        """
        return db.query(BookContentDB).filter(
            BookContentDB.title == title,
            BookContentDB.author == author
        ).first()

    @staticmethod
    def update_book(db: Session, book_id: str, **kwargs) -> Optional[BookContentDB]:
        """
        Update book content
        """
        db_book = db.query(BookContentDB).filter(BookContentDB.id == book_id).first()
        if db_book:
            for key, value in kwargs.items():
                if hasattr(db_book, key):
                    setattr(db_book, key, value)
            db.commit()
            db.refresh(db_book)
        return db_book

    @staticmethod
    def delete_book(db: Session, book_id: str) -> bool:
        """
        Delete a book by its ID
        """
        db_book = db.query(BookContentDB).filter(BookContentDB.id == book_id).first()
        if db_book:
            db.delete(db_book)
            db.commit()
            return True
        return False