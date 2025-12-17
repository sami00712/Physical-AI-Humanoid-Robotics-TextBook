"""
Qdrant client wrapper for vector database operations
"""
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams, PointStruct
import os
from dotenv import load_dotenv
from typing import List, Dict, Optional
import logging
import uuid

load_dotenv()

logger = logging.getLogger(__name__)

class QdrantManager:
    def __init__(self):
        url = os.getenv("QDRANT_URL")
        api_key = os.getenv("QDRANT_API_KEY")

        if not url or not api_key:
            raise ValueError("QDRANT_URL and QDRANT_API_KEY environment variables are required")

        self.client = QdrantClient(
            url=url,
            api_key=api_key,
            prefer_grpc=True
        )

        self.collection_name = "book_content"
        self.vector_size = 1024  # For Cohere embeddings
        self.distance = Distance.COSINE

        self._ensure_collection_exists()

    def _ensure_collection_exists(self):
        """
        Ensure the collection exists, create if it doesn't
        """
        try:
            # Check if collection exists
            self.client.get_collection(self.collection_name)
            logger.info(f"Collection {self.collection_name} already exists")
        except:
            # Create collection if it doesn't exist
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.vector_size,
                    distance=self.distance
                )
            )
            logger.info(f"Created collection {self.collection_name}")

    def store_chunks(self, chunks: List[Dict]) -> List[str]:
        """
        Store content chunks with their embeddings in Qdrant
        """
        try:
            points = []
            ids = []

            for chunk in chunks:
                point_id = str(uuid.uuid4())
                ids.append(point_id)

                point = PointStruct(
                    id=point_id,
                    vector=chunk["embedding"],
                    payload={
                        "book_id": chunk["book_id"],
                        "chunk_id": chunk["chunk_id"],
                        "chunk_index": chunk["chunk_index"],
                        "semantic_boundary": chunk.get("semantic_boundary", ""),
                        "content_preview": chunk["content"][:100] if len(chunk["content"]) > 100 else chunk["content"]
                    }
                )
                points.append(point)

            self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )

            logger.info(f"Stored {len(chunks)} chunks in Qdrant")
            return ids
        except Exception as e:
            logger.error(f"Error storing chunks in Qdrant: {str(e)}")
            raise

    def search_chunks(self, query_embedding: List[float], book_id: str, limit: int = 5) -> List[Dict]:
        """
        Search for relevant chunks based on query embedding
        """
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                query_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="book_id",
                            match=models.MatchValue(value=book_id)
                        )
                    ]
                ),
                limit=limit
            )

            return [
                {
                    "id": result.id,
                    "payload": result.payload,
                    "score": result.score
                }
                for result in results
            ]
        except Exception as e:
            logger.error(f"Error searching chunks in Qdrant: {str(e)}")
            raise

    def get_chunk_by_id(self, chunk_id: str) -> Optional[Dict]:
        """
        Retrieve a specific chunk by its ID
        """
        try:
            records = self.client.retrieve(
                collection_name=self.collection_name,
                ids=[chunk_id]
            )

            if records:
                return {
                    "id": records[0].id,
                    "payload": records[0].payload
                }
            return None
        except Exception as e:
            logger.error(f"Error retrieving chunk from Qdrant: {str(e)}")
            raise

    def delete_book_chunks(self, book_id: str):
        """
        Delete all chunks associated with a specific book
        """
        try:
            self.client.delete(
                collection_name=self.collection_name,
                points_selector=models.FilterSelector(
                    filter=models.Filter(
                        must=[
                            models.FieldCondition(
                                key="book_id",
                                match=models.MatchValue(value=book_id)
                            )
                        ]
                    )
                )
            )
            logger.info(f"Deleted chunks for book {book_id}")
        except Exception as e:
            logger.error(f"Error deleting book chunks from Qdrant: {str(e)}")
            raise