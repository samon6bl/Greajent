"""Custom error classes for the AI Dialogue Agent."""

from typing import Optional, Dict, Any


class AIAgentError(Exception):
    """Base exception class for AI Dialogue Agent."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}
    
    def __str__(self) -> str:
        if self.details:
            return f"{self.message} | Details: {self.details}"
        return self.message


class ModelError(AIAgentError):
    """Exception raised for model-related errors."""
    pass


class RAGError(AIAgentError):
    """Exception raised for RAG-related errors."""
    pass


class WeaviateError(AIAgentError):
    """Exception raised for Weaviate-related errors."""
    pass


class DocumentProcessingError(AIAgentError):
    """Exception raised for document processing errors."""
    pass


class ConfigurationError(AIAgentError):
    """Exception raised for configuration errors."""
    pass


class FileOperationError(AIAgentError):
    """Exception raised for file operation errors."""
    pass


def handle_error(error: Exception, context: str) -> None:
    """Centralized error handling function.
    
    Args:
        error: The exception that occurred
        context: Context where the error occurred
        
    Raises:
        AIAgentError: Wrapped error with context
    """
    if isinstance(error, AIAgentError):
        raise error
    
    error_mapping = {
        "model": ModelError,
        "rag": RAGError,
        "weaviate": WeaviateError,
        "document": DocumentProcessingError,
        "config": ConfigurationError,
        "file": FileOperationError,
    }
    
    error_type = error_mapping.get(context.lower(), AIAgentError)
    raise error_type(
        f"Error in {context}: {str(error)}",
        details={"original_error": type(error).__name__, "context": context}
    )
