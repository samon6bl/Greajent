"""Configuration settings for the AI Dialogue Agent."""
import os
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # Model configurations
    MODEL_PATH: str = Field(
        default="gguf/qwen3-Thinking-q8.gguf",
        description="Path to the primary LLM model"
    )
    RERANKER_MODEL_PATH: str = Field(
        default="gguf/qwen-reranker-q8.gguf",
        description="Path to the reranker model"
    )
    EMBEDDING_MODEL_PATH: str = Field(
        default="gguf/qwen3-embedding-4b-q8.gguf",
        description="Path to the embedding model"
    )
    
    # Weaviate configuration
    WEAVIATE_URL: str = Field(
        default="http://localhost:9999",
        description="Weaviate server URL"
    )
    WEAVIATE_CLASS_NAME: str = Field(
        default="Document",
        description="Weaviate class name for documents"
    )
    
    # Application settings
    CHUNK_SIZE: int = Field(
        default=1000,
        description="Document chunk size for RAG"
    )
    CHUNK_OVERLAP: int = Field(
        default=200,
        description="Overlap between document chunks"
    )
    MAX_TOKENS: int = Field(
        default=4096,
        description="Maximum tokens for model responses"
    )
    TEMPERATURE: float = Field(
        default=0.7,
        description="Model temperature for generation"
    )
    
    # File processing
    UPLOAD_DIR: str = Field(
        default="uploads",
        description="Directory for uploaded files"
    )
    SUPPORTED_FILE_TYPES: list = Field(
        default=[".md", ".txt", ".pdf", ".docx"],
        description="Supported file types for upload"
    )
    
    # UI settings
    PAGE_TITLE: str = Field(
        default="AI Dialogue Agent",
        description="Streamlit page title"
    )
    PAGE_ICON: str = Field(
        default="🤖",
        description="Streamlit page icon"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Create settings instance
settings = Settings()

# Ensure upload directory exists
Path(settings.UPLOAD_DIR).mkdir(exist_ok=True)
