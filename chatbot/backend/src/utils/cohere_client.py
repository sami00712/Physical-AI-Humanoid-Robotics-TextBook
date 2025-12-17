"""
Cohere API client wrapper with error handling
"""
import cohere
import os
from dotenv import load_dotenv
from typing import List, Optional
import logging

load_dotenv()

logger = logging.getLogger(__name__)

class CohereClient:
    def __init__(self):
        api_key = os.getenv("COHERE_API_KEY")
        if not api_key:
            raise ValueError("COHERE_API_KEY environment variable is required")

        self.client = cohere.Client(api_key)
        self.embed_model = "embed-multilingual-v3.0"
        self.generate_model = "command-r-plus"

    def embed_text(self, texts: List[str]) -> List[float]:
        """
        Generate embeddings for the provided texts
        """
        try:
            response = self.client.embed(
                texts=texts,
                model=self.embed_model,
                input_type="search_document"
            )
            return response.embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise

    def generate_response(self, prompt: str, context: str = "") -> str:
        """
        Generate a response using the Cohere model
        """
        try:
            if context:
                full_prompt = f"Context: {context}\n\nQuestion: {prompt}\n\nAnswer:"
            else:
                full_prompt = f"Question: {prompt}\n\nAnswer:"

            response = self.client.generate(
                model=self.generate_model,
                prompt=full_prompt,
                max_tokens=500,
                temperature=0.3,
                stop_sequences=["Question:", "\n\n"]
            )

            if response.generations:
                return response.generations[0].text.strip()
            else:
                return "I couldn't generate a response for your query."
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise

    def rerank(self, query: str, documents: List[str], top_n: int = 5) -> List[dict]:
        """
        Rerank documents based on relevance to the query
        """
        try:
            response = self.client.rerank(
                model="rerank-english-v2.0",
                query=query,
                documents=documents,
                top_n=top_n
            )
            return response.results
        except Exception as e:
            logger.error(f"Error reranking documents: {str(e)}")
            # If reranking fails, return documents in original order
            return [{"index": i, "relevance_score": 1.0} for i in range(min(top_n, len(documents)))]