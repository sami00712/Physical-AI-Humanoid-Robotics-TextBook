"""
Content chunk model for the RAG chatbot system
"""
from sqlalchemy.orm import Session
from ..database import SessionLocal
from .entities import ContentChunkDB
from typing import Optional, List
import uuid
from datetime import datetime

class ContentChunkModel:
    @staticmethod
    def create_chunk(db: Session, book_id: str, content: str, chunk_index: int,
                     semantic_boundary: Optional[str] = None, embedding_id: Optional[str] = None,
                     metadata: Optional[dict] = None) -> ContentChunkDB:
        """
        Create a new content chunk entry
        """
        db_chunk = ContentChunkDB(
            id=uuid.uuid4(),
            book_id=book_id,
            content=content,
            chunk_index=chunk_index,
            semantic_boundary=semantic_boundary,
            embedding_id=embedding_id,
            metadata=str(metadata) if metadata else None
        )
        db.add(db_chunk)
        db.commit()
        db.refresh(db_chunk)
        return db_chunk

    @staticmethod
    def get_chunk_by_id(db: Session, chunk_id: str) -> Optional[ContentChunkDB]:
        """
        Retrieve a chunk by its ID
        """
        return db.query(ContentChunkDB).filter(ContentChunkDB.id == chunk_id).first()

    @staticmethod
    def get_chunks_by_book(db: Session, book_id: str) -> List[ContentChunkDB]:
        """
        Retrieve all chunks for a specific book
        """
        return db.query(ContentChunkDB).filter(ContentChunkDB.book_id == book_id).all()

    @staticmethod
    def get_chunk_by_index(db: Session, book_id: str, chunk_index: int) -> Optional[ContentChunkDB]:
        """
        Retrieve a specific chunk by book ID and chunk index
        """
        return db.query(ContentChunkDB).filter(
            ContentChunkDB.book_id == book_id,
            ContentChunkDB.chunk_index == chunk_index
        ).first()

    @staticmethod
    def update_chunk(db: Session, chunk_id: str, **kwargs) -> Optional[ContentChunkDB]:
        """
        Update content chunk
        """
        db_chunk = db.query(ContentChunkDB).filter(ContentChunkDB.id == chunk_id).first()
        if db_chunk:
            for key, value in kwargs.items():
                if hasattr(db_chunk, key):
                    setattr(db_chunk, key, value)
            db.commit()
            db.refresh(db_chunk)
        return db_chunk

    @staticmethod
    def delete_chunk(db: Session, chunk_id: str) -> bool:
        """
        Delete a chunk by its ID
        """
        db_chunk = db.query(ContentChunkDB).filter(ContentChunkDB.id == chunk_id).first()
        if db_chunk:
            db.delete(db_chunk)
            db.commit()
            return True
        return False

    @staticmethod
    def delete_chunks_by_book(db: Session, book_id: str) -> int:
        """
        Delete all chunks for a specific book
        """
        chunks = db.query(ContentChunkDB).filter(ContentChunkDB.book_id == book_id).all()
        count = 0
        for chunk in chunks:
            db.delete(chunk)
            count += 1
        db.commit()
        return count