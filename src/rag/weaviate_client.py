"""Weaviate client for vector storage and retrieval."""

from typing import List, Dict, Any, Optional
import weaviate
from weaviate.util import generate_uuid5
from loguru import logger

from src.config import settings
from src.utils.errors import WeaviateError, handle_error


class WeaviateManager:
    """Manager for Weaviate vector database operations."""
    
    def __init__(self):
        self.client: Optional[weaviate.Client] = None
        self._connect()
    
    def _connect(self) -> None:
        """Connect to Weaviate instance."""
        try:
            self.client = weaviate.Client(
                url=settings.WEAVIATE_URL,
                timeout_config=(5, 60)  # (connect timeout, read timeout)
            )
            
            # Test connection with longer timeout for startup
            import time
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    if self.client.is_ready():
                        break
                    if attempt < max_retries - 1:
                        logger.warning(f"Weaviate not ready, retrying in 5 seconds... (attempt {attempt + 1}/{max_retries})")
                        time.sleep(5)
                    else:
                        raise WeaviateError("Weaviate server is not ready after multiple attempts")
                except Exception as retry_error:
                    if attempt < max_retries - 1:
                        logger.warning(f"Weaviate connection attempt {attempt + 1} failed: {retry_error}")
                        time.sleep(5)
                    else:
                        raise
            
            logger.info(f"Connected to Weaviate at {settings.WEAVIATE_URL}")
            self._create_schema()
            
        except Exception as e:
            logger.warning(f"Weaviate connection failed: {e}. Running in limited mode without vector storage.")
            self.client = None
            # Don't raise error, allow system to run without Weaviate
    
    def _create_schema(self) -> None:
        """Create the document schema in Weaviate."""
        try:
            class_name = settings.WEAVIATE_CLASS_NAME
            
            # Check if class already exists
            if self.client.schema.exists(class_name):
                logger.info(f"Schema '{class_name}' already exists")
                return
            
            # Define the schema with vectorizer enabled
            schema = {
                "class": class_name,
                "description": "Document chunks for RAG system",
                "vectorizer": "text2vec-transformers",  # Enable vectorization
                "properties": [
                    {
                        "name": "content",
                        "dataType": ["text"],
                        "description": "Document chunk content"
                    },
                    {
                        "name": "file_name",
                        "dataType": ["string"],
                        "description": "Original file name"
                    },
                    {
                        "name": "file_type",
                        "dataType": ["string"],
                        "description": "File type (md, pdf, docx, etc.)"
                    },
                    {
                        "name": "file_path",
                        "dataType": ["string"],
                        "description": "Original file path"
                    },
                    {
                        "name": "chunk_id",
                        "dataType": ["int"],
                        "description": "Chunk ID within the document"
                    },
                    {
                        "name": "chunk_start",
                        "dataType": ["int"],
                        "description": "Start position of chunk in original text"
                    },
                    {
                        "name": "chunk_end",
                        "dataType": ["int"],
                        "description": "End position of chunk in original text"
                    },
                    {
                        "name": "metadata",
                        "dataType": ["string"],
                        "description": "JSON string of additional metadata"
                    }
                ]
            }
            
            self.client.schema.create_class(schema)
            logger.info(f"Created schema '{class_name}' with vectorization enabled")
            
        except Exception as e:
            handle_error(e, "weaviate")
    
    def upload_document_chunks(self, chunks: List[Dict[str, Any]]) -> List[str]:
        """Upload document chunks to Weaviate.
        
        Args:
            chunks: List of document chunks with content and metadata
            
        Returns:
            List of UUIDs for uploaded chunks
        """
        try:
            if not self.client:
                logger.warning("Weaviate client not connected, skipping upload")
                return []
            
            class_name = settings.WEAVIATE_CLASS_NAME
            uuids = []
            
            with self.client.batch as batch:
                batch.batch_size = 100
                
                for chunk in chunks:
                    # Generate unique ID based on content and metadata
                    chunk_id = f"{chunk['metadata']['file_path']}_{chunk['chunk_id']}"
                    uuid = generate_uuid5(chunk_id)
                    
                    # Prepare properties
                    properties = {
                        "content": chunk["content"],
                        "file_name": chunk["metadata"]["file_name"],
                        "file_type": chunk["metadata"]["file_type"],
                        "file_path": chunk["metadata"]["file_path"],
                        "chunk_id": chunk["chunk_id"],
                        "chunk_start": chunk["metadata"]["chunk_start"],
                        "chunk_end": chunk["metadata"]["chunk_end"],
                        "metadata": str(chunk["metadata"])
                    }
                    
                    # Add object to batch
                    batch.add_data_object(
                        data_object=properties,
                        class_name=class_name,
                        uuid=uuid
                    )
                    
                    uuids.append(uuid)
            
            logger.info(f"Uploaded {len(uuids)} chunks to Weaviate")
            
            return uuids
            
        except Exception as e:
            handle_error(e, "weaviate")
    
    def search_similar_documents(
        self,
        query: str,
        limit: int = 10,
        certainty: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Search for similar documents using vector similarity.
        
        Args:
            query: Search query text
            limit: Maximum number of results
            certainty: Minimum similarity threshold
            
        Returns:
            List of similar documents with metadata
        """
        try:
            if not self.client:
                logger.warning("Weaviate client not connected, returning empty results")
                return []
            
            class_name = settings.WEAVIATE_CLASS_NAME
            
            # Try with nearText first (requires vectorization)
            try:
                # Build GraphQL query with nearText
                escaped_query = query.replace('"', '\\"')
                graphql_query = f"""
                {{
                    Get {{
                        {class_name}(
                            nearText: {{
                                concepts: ["{escaped_query}"]
                                certainty: {certainty}
                            }}
                            limit: {limit}
                        ) {{
                            content
                            file_name
                            file_type
                            file_path
                            chunk_id
                            chunk_start
                            chunk_end
                            metadata
                            _additional {{
                                certainty
                                id
                            }}
                        }}
                    }}
                }}
                """
                
                result = self.client.query.raw(graphql_query)
                
                if "errors" in result:
                    # If nearText fails, try alternative approaches
                    error_msg = str(result["errors"])
                    if "nearText" in error_msg or "Unknown argument" in error_msg:
                        logger.warning("nearText not available, trying fallback search")
                        return self._search_documents_fallback(query, limit)
                    else:
                        raise WeaviateError(f"GraphQL query failed: {result['errors']}")
                
                documents = result.get("data", {}).get("Get", {}).get(class_name, [])
                logger.info(f"Found {len(documents)} similar documents using nearText")
                return documents
                
            except Exception as e:
                error_msg = str(e)
                if "nearText" in error_msg or "Unknown argument" in error_msg or "vector" in error_msg.lower():
                    logger.warning("Vector search not available, falling back to text search")
                    return self._search_documents_fallback(query, limit)
                else:
                    logger.error(f"Search error: {e}")
                    return []  # Return empty list to allow graceful degradation
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []  # Return empty list on any error to allow graceful degradation
    
    def _search_documents_fallback(
        self,
        query: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Fallback search using text matching when vector search is not available.
        
        Args:
            query: Search query text
            limit: Maximum number of results
            
        Returns:
            List of matching documents with metadata
        """
        try:
            if not self.client:
                return []
            
            class_name = settings.WEAVIATE_CLASS_NAME
            
            # Use where filter to search for documents containing query terms
            # This is a simple text-based fallback when vector search isn't available
            where_filter = {
                "path": ["content"],
                "operator": "Like",
                "valueText": f"*{query}*"
            }
            
            result = self.client.query.get(
                class_name,
                ["content", "file_name", "file_type", "file_path", "chunk_id", 
                 "chunk_start", "chunk_end", "metadata", "_additional { id }"]
            ).with_where(where_filter).with_limit(limit).do()
            
            if "errors" in result:
                logger.warning(f"Fallback search failed: {result['errors']}")
                return []
            
            documents = result.get("data", {}).get("Get", {}).get(class_name, [])
            logger.info(f"Found {len(documents)} documents using fallback text search")
            return documents
            
        except Exception as e:
            logger.warning(f"Fallback search failed: {e}")
            return []
    
    def delete_document(self, file_path: str) -> bool:
        """Delete all chunks for a specific document.
        
        Args:
            file_path: Path of the document to delete
            
        Returns:
            True if deletion was successful
        """
        try:
            if not self.client:
                logger.warning("Weaviate client not connected, cannot delete document")
                return False
            
            class_name = settings.WEAVIATE_CLASS_NAME
            
            # Find all chunks for this document
            where_filter = {
                "path": ["file_path"],
                "operator": "Equal",
                "valueString": file_path
            }
            
            result = self.client.query.get(
                class_name,
                ["_additional { id }"]
            ).with_where(where_filter).do()
            
            if "errors" in result:
                logger.error(f"Query failed: {result['errors']}")
                return False
            
            chunks = result.get("data", {}).get("Get", {}).get(class_name, [])
            
            # Delete each chunk
            for chunk in chunks:
                chunk_id = chunk["_additional"]["id"]
                self.client.data_object.delete(
                    uuid=chunk_id,
                    class_name=class_name
                )
            
            logger.info(f"Deleted {len(chunks)} chunks for document: {file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Document deletion failed: {e}")
            return False
    
    def get_document_count(self) -> int:
        """Get total count of documents in the database.
        
        Returns:
            Total number of document chunks
        """
        try:
            if not self.client:
                return 0
            
            class_name = settings.WEAVIATE_CLASS_NAME
            
            result = self.client.query.aggregate(class_name).with_meta_count().do()
            
            if "errors" in result:
                logger.error(f"Aggregation failed: {result['errors']}")
                return 0
            
            count = result.get("data", {}).get("Aggregate", {}).get(class_name, [{}])[0].get("meta", {}).get("count", 0)
            
            return count
            
        except Exception as e:
            logger.error(f"Document count failed: {e}")
            return 0
    
    def close(self) -> None:
        """Close the Weaviate connection."""
        if self.client:
            # Weaviate client doesn't have an explicit close method
            self.client = None
            logger.info("Weaviate connection closed")


# Global Weaviate manager instance
weaviate_manager = WeaviateManager()
