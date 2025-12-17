"""
Logging configuration for the RAG chatbot system
"""
import logging
import sys
from datetime import datetime
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

def setup_logging(log_level: Optional[str] = None):
    """
    Set up logging configuration for the application
    """
    if log_level is None:
        log_level = os.getenv("LOG_LEVEL", "INFO")

    # Convert string to logging level
    numeric_level = getattr(logging, log_level.upper(), None)
    if not isinstance(numeric_level, int):
        raise ValueError(f'Invalid log level: {log_level}')

    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)
    root_logger.addHandler(console_handler)

    # Reduce noise from third-party libraries
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("qdrant_client").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)

    return root_logger

def get_logger(name: str) -> logging.Logger:
    """
    Get a logger with the specified name
    """
    return logging.getLogger(name)

class CustomExceptionHandler:
    """
    Custom exception handler with structured logging
    """
    def __init__(self, logger: logging.Logger):
        self.logger = logger

    def handle_error(self, error: Exception, context: str = "", user_id: Optional[str] = None):
        """
        Log error with structured information
        """
        error_info = {
            "timestamp": datetime.utcnow().isoformat(),
            "context": context,
            "error_type": type(error).__name__,
            "error_message": str(error),
            "user_id": user_id
        }

        self.logger.error(f"Error occurred in {context}: {str(error)}", extra=error_info)
        return error_info

# Initialize logging
logger = setup_logging()