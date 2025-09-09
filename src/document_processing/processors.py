"""Document processors for different file types."""

import re
from pathlib import Path
from typing import List, Dict, Any, Optional
import markdown
import pypdf
import docx
from loguru import logger

from src.utils.errors import DocumentProcessingError, handle_error
from src.config import settings


class DocumentChunk:
    """Represents a chunk of processed document."""
    
    def __init__(self, content: str, metadata: Dict[str, Any], chunk_id: int):
        self.content = content
        self.metadata = metadata
        self.chunk_id = chunk_id
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert chunk to dictionary format."""
        return {
            "content": self.content,
            "metadata": self.metadata,
            "chunk_id": self.chunk_id
        }


class BaseProcessor:
    """Base class for document processors."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def process(self, file_path: Path) -> List[DocumentChunk]:
        """Process a document file."""
        raise NotImplementedError
    
    def chunk_text(self, text: str, metadata: Dict[str, Any]) -> List[DocumentChunk]:
        """Split text into overlapping chunks."""
        chunks = []
        text_length = len(text)
        
        # Clean and normalize text
        text = self._clean_text(text)
        
        chunk_id = 0
        start = 0
        
        while start < text_length:
            # Find the end of the chunk
            end = start + self.chunk_size
            
            # If this is not the last chunk, try to break at a sentence or paragraph
            if end < text_length:
                end = self._find_break_point(text, start, end)
            
            # Extract chunk
            chunk_text = text[start:end].strip()
            
            if chunk_text:
                chunk_metadata = metadata.copy()
                chunk_metadata.update({
                    "chunk_start": start,
                    "chunk_end": end,
                    "chunk_length": len(chunk_text)
                })
                
                chunks.append(DocumentChunk(
                    content=chunk_text,
                    metadata=chunk_metadata,
                    chunk_id=chunk_id
                ))
                
                chunk_id += 1
            
            # Move to next chunk
            start = end - self.chunk_overlap
            
            # Prevent infinite loops
            if start >= text_length:
                break
        
        return chunks
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters that might cause issues
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}]', '', text)
        return text.strip()
    
    def _find_break_point(self, text: str, start: int, end: int) -> int:
        """Find a good breaking point for chunking."""
        # Try to break at paragraph first
        paragraph_break = text.rfind('\n\n', start, end)
        if paragraph_break != -1:
            return paragraph_break + 2
        
        # Try to break at sentence
        sentence_break = text.rfind('. ', start, end)
        if sentence_break != -1:
            return sentence_break + 2
        
        # Try to break at comma
        comma_break = text.rfind(', ', start, end)
        if comma_break != -1:
            return comma_break + 2
        
        # Fallback to word break
        word_break = text.rfind(' ', start, end)
        if word_break != -1:
            return word_break
        
        return end


class MarkdownProcessor(BaseProcessor):
    """Processor for Markdown files."""
    
    def process(self, file_path: Path) -> List[DocumentChunk]:
        """Process a Markdown file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extract metadata from frontmatter if present
            metadata = self._extract_metadata(content)
            metadata["file_type"] = "markdown"
            metadata["file_path"] = str(file_path)
            metadata["file_name"] = file_path.name
            
            # Remove frontmatter if present
            content = self._remove_frontmatter(content)
            
            # Convert markdown to plain text for better processing
            html = markdown.markdown(content)
            text = self._html_to_text(html)
            
            return self.chunk_text(text, metadata)
            
        except Exception as e:
            handle_error(e, "document")
    
    def _extract_metadata(self, content: str) -> Dict[str, Any]:
        """Extract metadata from markdown frontmatter."""
        metadata = {}
        
        # Check for YAML frontmatter
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                frontmatter = parts[1].strip()
                # Simple YAML parsing for basic metadata
                for line in frontmatter.split('\n'):
                    if ':' in line:
                        key, value = line.split(':', 1)
                        metadata[key.strip()] = value.strip()
        
        return metadata
    
    def _remove_frontmatter(self, content: str) -> str:
        """Remove YAML frontmatter from markdown content."""
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                return parts[2].strip()
        return content
    
    def _html_to_text(self, html: str) -> str:
        """Convert HTML to plain text."""
        # Simple HTML to text conversion
        text = re.sub(r'<[^>]+>', '', html)
        return text.strip()


class PDFProcessor(BaseProcessor):
    """Processor for PDF files."""
    
    def process(self, file_path: Path) -> List[DocumentChunk]:
        """Process a PDF file."""
        try:
            text = ""
            with open(file_path, 'rb') as f:
                pdf_reader = pypdf.PdfReader(f)
                
                metadata = {
                    "file_type": "pdf",
                    "file_path": str(file_path),
                    "file_name": file_path.name,
                    "page_count": len(pdf_reader.pages)
                }
                
                # Extract text from all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n\n--- Page {page_num + 1} ---\n\n"
                        text += page_text
            
            return self.chunk_text(text, metadata)
            
        except Exception as e:
            handle_error(e, "document")


class DOCXProcessor(BaseProcessor):
    """Processor for DOCX files."""
    
    def process(self, file_path: Path) -> List[DocumentChunk]:
        """Process a DOCX file."""
        try:
            doc = docx.Document(file_path)
            
            metadata = {
                "file_type": "docx",
                "file_path": str(file_path),
                "file_name": file_path.name
            }
            
            # Extract text from all paragraphs
            text = ""
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n\n"
            
            return self.chunk_text(text, metadata)
            
        except Exception as e:
            handle_error(e, "document")


class TextProcessor(BaseProcessor):
    """Processor for plain text files."""
    
    def process(self, file_path: Path) -> List[DocumentChunk]:
        """Process a text file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            metadata = {
                "file_type": "text",
                "file_path": str(file_path),
                "file_name": file_path.name
            }
            
            return self.chunk_text(content, metadata)
            
        except Exception as e:
            handle_error(e, "document")


class DocumentProcessorFactory:
    """Factory for creating appropriate document processors."""
    
    _processors = {
        '.md': MarkdownProcessor,
        '.markdown': MarkdownProcessor,
        '.pdf': PDFProcessor,
        '.docx': DOCXProcessor,
        '.txt': TextProcessor,
        '.text': TextProcessor,
    }
    
    @classmethod
    def get_processor(cls, file_path: Path) -> BaseProcessor:
        """Get the appropriate processor for a file."""
        file_extension = file_path.suffix.lower()
        
        processor_class = cls._processors.get(file_extension)
        if processor_class is None:
            raise DocumentProcessingError(
                f"Unsupported file type: {file_extension}",
                details={"file_path": str(file_path)}
            )
        
        return processor_class(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP
        )
    
    @classmethod
    def process_document(cls, file_path: Path) -> List[DocumentChunk]:
        """Process a document using the appropriate processor."""
        processor = cls.get_processor(file_path)
        return processor.process(file_path)


# Convenience function
def process_document(file_path: Path) -> List[DocumentChunk]:
    """Convenience function to process a document."""
    return DocumentProcessorFactory.process_document(file_path)
