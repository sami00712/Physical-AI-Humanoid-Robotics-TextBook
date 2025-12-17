"""
Book service for the RAG chatbot system
"""
from sqlalchemy.orm import Session
from typing import Optional, List
import logging
from ..models.book_content import BookContentModel
from ..models.content_chunk import ContentChunkModel
from ..models.entities import BookContent as BookContentPydantic
from ..utils.logging_config import get_logger

logger = get_logger(__name__)

class BookService:
    def __init__(self, db: Session):
        self.db = db

    def create_book(self, title: str, author: str, content: Optional[str] = None, metadata: Optional[dict] = None):
        """
        Create a new book with the given information
        """
        try:
            db_book = BookContentModel.create_book(
                self.db, title, author, content, metadata
            )
            logger.info(f"Created book with ID: {db_book.id}")
            return db_book
        except Exception as e:
            logger.error(f"Error creating book: {str(e)}")
            raise

    def get_book_by_id(self, book_id: str):
        """
        Retrieve a book by its ID
        """
        try:
            book = BookContentModel.get_book_by_id(self.db, book_id)
            if book:
                logger.info(f"Retrieved book: {book.title} by {book.author}")
            else:
                logger.warning(f"Book with ID {book_id} not found")
            return book
        except Exception as e:
            logger.error(f"Error retrieving book by ID {book_id}: {str(e)}")
            raise

    def get_book_by_title_author(self, title: str, author: str):
        """
        Retrieve a book by its title and author
        """
        try:
            book = BookContentModel.get_book_by_title_author(self.db, title, author)
            if book:
                logger.info(f"Retrieved book: {book.title} by {book.author}")
            else:
                logger.warning(f"Book with title '{title}' by '{author}' not found")
            return book
        except Exception as e:
            logger.error(f"Error retrieving book by title and author: {str(e)}")
            raise

    def update_book(self, book_id: str, **kwargs):
        """
        Update book information
        """
        try:
            updated_book = BookContentModel.update_book(self.db, book_id, **kwargs)
            if updated_book:
                logger.info(f"Updated book with ID: {book_id}")
            else:
                logger.warning(f"Book with ID {book_id} not found for update")
            return updated_book
        except Exception as e:
            logger.error(f"Error updating book with ID {book_id}: {str(e)}")
            raise

    def delete_book(self, book_id: str) -> bool:
        """
        Delete a book and all its associated content chunks
        """
        try:
            # First delete all content chunks associated with this book
            deleted_chunks_count = ContentChunkModel.delete_chunks_by_book(self.db, book_id)
            logger.info(f"Deleted {deleted_chunks_count} chunks for book {book_id}")

            # Then delete the book itself
            result = BookContentModel.delete_book(self.db, book_id)
            if result:
                logger.info(f"Deleted book with ID: {book_id}")
            else:
                logger.warning(f"Book with ID {book_id} not found for deletion")
            return result
        except Exception as e:
            logger.error(f"Error deleting book with ID {book_id}: {str(e)}")
            raise

    def list_books(self, limit: int = 50) -> List:
        """
        List all books in the system (with pagination)
        """
        try:
            # For now, we'll use a direct query since we don't have a specific method in the model
            from ..models.entities import BookContentDB
            books = self.db.query(BookContentDB).order_by(BookContentDB.created_at.desc()).limit(limit).all()
            logger.info(f"Retrieved {len(books)} books")
            return books
        except Exception as e:
            logger.error(f"Error listing books: {str(e)}")
            raise