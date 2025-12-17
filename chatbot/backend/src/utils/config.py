"""
Configuration management for the RAG chatbot system
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings(BaseSettings):
    # API Configuration
    api_title: str = "RAG Chatbot for Published Book API"
    api_version: str = "1.0.0"
    api_description: str = "API for querying book content using RAG system"

    # Cohere Configuration
    cohere_api_key: str = os.getenv("COHERE_API_KEY", "")
    cohere_embed_model: str = "embed-multilingual-v3.0"
    cohere_generate_model: str = "command-r-plus"

    # Qdrant Configuration
    qdrant_url: str = os.getenv("QDRANT_URL", "")
    qdrant_api_key: str = os.getenv("QDRANT_API_KEY", "")
    qdrant_collection_name: str = "book_content"

    # Database Configuration
    neon_database_url: str = os.getenv("NEON_DATABASE_URL", "")

    # Application Configuration
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    max_query_length: int = int(os.getenv("MAX_QUERY_LENGTH", "1000"))
    max_selected_text_length: int = int(os.getenv("MAX_SELECTED_TEXT_LENGTH", "5000"))
    response_timeout: int = 30  # seconds
    embedding_batch_size: int = 10

    # Validation
    class Config:
        env_file = ".env"
        case_sensitive = True

    def validate_config(self):
        """
        Validate that all required configuration values are present
        """
        errors = []

        if not self.cohere_api_key:
            errors.append("COHERE_API_KEY is required")

        if not self.qdrant_url:
            errors.append("QDRANT_URL is required")

        if not self.qdrant_api_key:
            errors.append("QDRANT_API_KEY is required")

        if not self.neon_database_url:
            errors.append("NEON_DATABASE_URL is required")

        if errors:
            raise ValueError(f"Configuration validation failed: {'; '.join(errors)}")

        return True

# Create global settings instance
settings = Settings()

# Validate configuration on import
try:
    settings.validate_config()
except ValueError as e:
    print(f"Configuration error: {e}")
    raise