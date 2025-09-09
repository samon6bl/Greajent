"""RAG system orchestrator combining all RAG components."""

from typing import List, Dict, Any, Optional
from pathlib import Path
from loguru import logger

from src.config import settings
from src.utils.errors import RAGError, handle_error
from src.models.llm_config import model_manager
from src.document_processing.processors import process_document, DocumentChunk
from src.rag.weaviate_client import weaviate_manager


class RAGSystem:
    """Main RAG system orchestrator."""
    
    def __init__(self):
        self.model_manager = model_manager
        self.weaviate_manager = weaviate_manager
    
    def upload_document(self, file_path: Path) -> bool:
        """Upload a document to the RAG system.
        
        Args:
            file_path: Path to the document file
            
        Returns:
            True if upload was successful
        """
        try:
            logger.info(f"Processing document: {file_path}")
            
            # Process document into chunks
            chunks = process_document(file_path)
            logger.info(f"Created {len(chunks)} chunks from document")
            
            # Check if Weaviate is available
            if self.weaviate_manager.client is None:
                logger.warning("Weaviate not available. Document processed but not stored in vector database.")
                logger.info(f"Document {file_path.name} processed successfully with {len(chunks)} chunks")
                return True
            
            # Convert chunks to dictionary format
            chunk_dicts = [chunk.to_dict() for chunk in chunks]
            
            # Upload to Weaviate
            uuids = self.weaviate_manager.upload_document_chunks(chunk_dicts)
            logger.info(f"Uploaded {len(uuids)} chunks to Weaviate")
            
            return True
            
        except Exception as e:
            handle_error(e, "rag")
    
    def query_documents(
        self,
        query: str,
        top_k: int = 10,
        rerank: bool = True
    ) -> List[Dict[str, Any]]:
        """Query documents using RAG.
        
        Args:
            query: User query
            top_k: Number of documents to retrieve
            rerank: Whether to use reranking
            
        Returns:
            List of relevant document chunks with metadata
        """
        try:
            logger.info(f"Processing query: {query}")
            
            # Search for similar documents
            initial_results = self.weaviate_manager.search_similar_documents(
                query=query,
                limit=top_k * 2 if rerank else top_k,  # Get more if reranking
                certainty=0.5
            )
            
            logger.info(f"Found {len(initial_results)} initial results")
            
            if not initial_results:
                return []
            
            # Rerank if requested
            if rerank:
                results = self._rerank_results(query, initial_results, top_k)
            else:
                results = initial_results[:top_k]
            
            logger.info(f"Returning {len(results)} final results")
            return results
            
        except Exception as e:
            handle_error(e, "rag")
    
    def _rerank_results(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_k: int
    ) -> List[Dict[str, Any]]:
        """Rerank documents based on relevance to query.
        
        Args:
            query: User query
            documents: List of documents to rerank
            top_k: Number of documents to return
            
        Returns:
            Reranked list of documents
        """
        try:
            reranker = self.model_manager.get_reranker()
            
            # Create reranking prompts
            reranking_scores = []
            
            for doc in documents:
                prompt = f"""Given the query: "{query}"
                
                Rate the relevance of this document chunk on a scale of 1-10:
                {doc['content']}
                
                Provide only the numerical score (1-10):"""
                
                try:
                    score_text = reranker(prompt)
                    score = float(score_text.strip())
                    reranking_scores.append(min(max(score, 1), 10))  # Clamp to 1-10
                except (ValueError, AttributeError):
                    # Fallback to certainty score from Weaviate
                    certainty = doc.get('_additional', {}).get('certainty', 0)
                    reranking_scores.append(certainty * 10)
            
            # Combine documents with scores and sort
            scored_docs = list(zip(documents, reranking_scores))
            scored_docs.sort(key=lambda x: x[1], reverse=True)
            
            # Return top documents
            reranked_docs = [doc for doc, score in scored_docs[:top_k]]
            
            logger.info(f"Reranked {len(documents)} documents to top {len(reranked_docs)}")
            return reranked_docs
            
        except Exception as e:
            logger.warning(f"Reranking failed, using original ranking: {e}")
            return documents[:top_k]
    
    def generate_response(
        self,
        query: str,
        context_docs: List[Dict[str, Any]],
        stream: bool = False
    ) -> str:
        """Generate a response using the LLM and retrieved context.
        
        Args:
            query: User query
            context_docs: Retrieved context documents
            stream: Whether to stream the response
            
        Returns:
            Generated response text
        """
        try:
            if not context_docs:
                # No context available, use general knowledge
                prompt = f"""Question: {query}
                
                Please provide a helpful response based on your general knowledge."""
            else:
                # Build context from retrieved documents
                context_text = "\n\n".join([
                    f"Document {i+1}:\n{doc['content']}"
                    for i, doc in enumerate(context_docs)
                ])
                
                prompt = f"""Based on the following context, please answer the question:

Context:
{context_text}

Question: {query}

Please provide a comprehensive answer based on the context above. If the context doesn't contain enough information, mention that and provide what information you can."""
            
            # Get LLM response
            llm = self.model_manager.get_llm()
            response = llm(prompt)
            
            return response
            
        except Exception as e:
            handle_error(e, "rag")
    
    def delete_document(self, file_path: str) -> bool:
        """Delete a document from the RAG system.
        
        Args:
            file_path: Path of the document to delete
            
        Returns:
            True if deletion was successful
        """
        try:
            return self.weaviate_manager.delete_document(file_path)
        except Exception as e:
            handle_error(e, "rag")
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get statistics about the RAG system.
        
        Returns:
            Dictionary with system statistics
        """
        try:
            if self.weaviate_manager.client is not None:
                doc_count = self.weaviate_manager.get_document_count()
            else:
                doc_count = 0
            
            return {
                "total_documents": doc_count,
                "models_loaded": self.model_manager.primary_llm is not None,
                "weaviate_connected": self.weaviate_manager.client is not None
            }
        except Exception as e:
            handle_error(e, "rag")


# Global RAG system instance
rag_system = RAGSystem()
