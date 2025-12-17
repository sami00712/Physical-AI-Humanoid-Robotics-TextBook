"""
RAG (Retrieval-Augmented Generation) service for the chatbot
"""
from sqlalchemy.orm import Session
from typing import Optional, List, Dict
import logging
import time
from ..utils.cohere_client import CohereClient
from ..utils.qdrant_client import QdrantManager
from ..models.user_query import UserQueryModel
from ..models.response import ResponseModel
from ..models.content_chunk import ContentChunkModel
from ..utils.logging_config import get_logger
from ..utils.performance_monitor import monitor_rag_operation, monitor_external_call, monitor_db_operation

logger = get_logger(__name__)

class RAGService:
    def __init__(self, db: Session):
        self.db = db
        self.cohere_client = CohereClient()
        self.qdrant_manager = QdrantManager()

    @monitor_rag_operation("query_book_content")
    def query_book_content(self, query_text: str, book_id: str, session_id: Optional[str] = None) -> Dict:
        """
        Process a general query about book content using RAG
        """
        start_time = time.time()

        try:
            # Create user query record
            with monitor_db_operation("create_user_query"):
                user_query = UserQueryModel.create_query(
                    self.db,
                    query_text=query_text,
                    query_type="general",
                    book_id=book_id,
                    session_id=session_id
                )

            # Generate embedding for the query
            with monitor_external_call("cohere_embed_text"):
                query_embeddings = self.cohere_client.embed_text([query_text])
            query_embedding = query_embeddings[0] if query_embeddings else []

            if not query_embedding:
                raise ValueError("Could not generate embedding for query")

            # Search for relevant chunks in Qdrant
            with monitor_external_call("qdrant_search_chunks"):
                relevant_chunks = self.qdrant_manager.search_chunks(
                    query_embedding, book_id, limit=5
                )

            # Extract content from relevant chunks
            context_parts = []
            chunk_ids = []
            for chunk_result in relevant_chunks:
                chunk_payload = chunk_result["payload"]
                with monitor_external_call("qdrant_get_chunk_by_id"):
                    chunk_content = self.qdrant_manager.get_chunk_by_id(chunk_result["id"])
                if chunk_content:
                    context_parts.append(chunk_content["payload"]["content_preview"])
                    chunk_ids.append(chunk_result["id"])

            context = "\n\n".join(context_parts) if context_parts else ""

            # Generate response using Cohere
            if context:
                with monitor_external_call("cohere_generate_response"):
                    response_text = self.cohere_client.generate_response(query_text, context)
            else:
                response_text = "I couldn't find relevant information in the book to answer your question."

            # Calculate confidence score based on search results and response quality
            confidence_score = self._calculate_confidence_score(relevant_chunks, response_text)

            # Calculate processing time
            processing_time = int((time.time() - start_time) * 1000)  # Convert to milliseconds

            # Create response record
            with monitor_db_operation("create_response"):
                response = ResponseModel.create_response(
                    self.db,
                    query_id=str(user_query.id),
                    response_text=response_text,
                    confidence_score=confidence_score,
                    retrieved_chunks=chunk_ids,
                    processing_time=processing_time
                )

            logger.info(f"Processed general query for book {book_id}, processing time: {processing_time}ms")

            return {
                "answer": response_text,
                "confidence_score": confidence_score,
                "processing_time_ms": processing_time,
                "sources": chunk_ids
            }

        except Exception as e:
            logger.error(f"Error processing general query: {str(e)}")
            processing_time = int((time.time() - start_time) * 1000)
            return {
                "answer": "Sorry, I encountered an error processing your query. Please try again.",
                "confidence_score": 0.0,
                "processing_time_ms": processing_time,
                "sources": []
            }

    @monitor_rag_operation("query_selected_text")
    def query_selected_text(self, query_text: str, selected_text: str, book_id: str, session_id: Optional[str] = None) -> Dict:
        """
        Process a query specifically about user-selected text
        """
        start_time = time.time()

        try:
            # Create user query record
            with monitor_db_operation("create_user_query_selected_text"):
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
            with monitor_external_call("cohere_generate_response_selected_text"):
                response_text = self.cohere_client.generate_response(query_text, selected_text)

            # Calculate confidence score (for selected text, we can be more confident if we have the text)
            confidence_score = min(0.9, len(selected_text) / 1000)  # Basic confidence based on text length

            # Calculate processing time
            processing_time = int((time.time() - start_time) * 1000)  # Convert to milliseconds

            # Create response record
            with monitor_db_operation("create_response_selected_text"):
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

    def _calculate_confidence_score(self, relevant_chunks: List[Dict], response_text: str) -> float:
        """
        Calculate a confidence score based on search results and response quality
        """
        if not relevant_chunks:
            return 0.2  # Low confidence if no relevant chunks found

        # Base confidence on number of relevant chunks and their scores
        avg_score = sum([chunk.get("score", 0) for chunk in relevant_chunks]) / len(relevant_chunks)

        # Adjust based on response length (very short responses might be less confident)
        response_length_factor = min(1.0, len(response_text) / 50)

        # Combine factors
        confidence = (avg_score * 0.7) + (response_length_factor * 0.3)

        # Ensure it's within bounds
        return max(0.0, min(1.0, confidence))

    def validate_content_for_rag(self, content: str) -> bool:
        """
        Validate that content is suitable for RAG processing
        """
        if not content or len(content.strip()) < 100:
            return False
        return True

    def chunk_and_store_content(self, book_id: str, content: str, chunk_size: int = 1000, overlap: int = 100):
        """
        Chunk content and store in vector database
        """
        try:
            # Simple chunking by character count with overlap
            chunks = []
            start = 0
            content_length = len(content)

            while start < content_length:
                end = start + chunk_size

                # If this is the last chunk, make sure we include all remaining content
                if end >= content_length:
                    end = content_length
                else:
                    # Try to break at sentence boundary if possible
                    while end < content_length and end - start < chunk_size + 200:
                        if content[end] in '.!?':
                            end += 1
                            break
                        end += 1

                chunk_text = content[start:end]

                # Create embedding for the chunk
                embeddings = self.cohere_client.embed_text([chunk_text])
                embedding = embeddings[0] if embeddings else []

                if embedding:
                    chunk_data = {
                        "content": chunk_text,
                        "book_id": book_id,
                        "chunk_id": f"chunk_{len(chunks)}",
                        "embedding": embedding,
                        "chunk_index": len(chunks),
                        "semantic_boundary": "paragraph"  # Could be more sophisticated
                    }
                    chunks.append(chunk_data)

                # Move start position with overlap
                start = end - overlap if end < content_length else end

                # Ensure progress is made to avoid infinite loop
                if start == end:
                    start += chunk_size  # Fallback to fixed size if no sentence boundary found

            # Store chunks in Qdrant
            chunk_ids = self.qdrant_manager.store_chunks(chunks)

            # Also store chunk metadata in our SQL database
            for i, chunk_data in enumerate(chunks):
                ContentChunkModel.create_chunk(
                    self.db,
                    book_id=book_id,
                    content=chunk_data["content"],
                    chunk_index=i,
                    embedding_id=chunk_ids[i] if i < len(chunk_ids) else None,
                    semantic_boundary=chunk_data.get("semantic_boundary")
                )

            logger.info(f"Stored {len(chunks)} content chunks for book {book_id}")
            return len(chunks)

        except Exception as e:
            logger.error(f"Error chunking and storing content for book {book_id}: {str(e)}")
            raise