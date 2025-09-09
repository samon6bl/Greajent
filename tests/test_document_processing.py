"""Tests for document processing functionality."""

import pytest
from pathlib import Path
import tempfile

from src.document_processing.processors import (
    MarkdownProcessor, TextProcessor, DocumentProcessorFactory,
    process_document
)
from src.config import settings


class TestDocumentProcessing:
    """Test suite for document processing."""
    
    def test_markdown_processor(self):
        """Test Markdown document processing."""
        # Create a temporary markdown file
        markdown_content = """# Test Document
        
This is a test document with some content.
It has multiple paragraphs and should be processed correctly.

## Second Section
        
More content here with details about the topic."""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write(markdown_content)
            temp_path = Path(f.name)
        
        try:
            processor = MarkdownProcessor(chunk_size=100, chunk_overlap=20)
            chunks = processor.process(temp_path)
            
            assert len(chunks) > 0
            assert all(chunk.content for chunk in chunks)
            assert all(chunk.metadata['file_type'] == 'markdown' for chunk in chunks)
            
        finally:
            temp_path.unlink()
    
    def test_text_processor(self):
        """Test plain text document processing."""
        text_content = """This is a test text document.
It contains multiple sentences and paragraphs.
The processor should handle this correctly."""
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(text_content)
            temp_path = Path(f.name)
        
        try:
            processor = TextProcessor(chunk_size=50, chunk_overlap=10)
            chunks = processor.process(temp_path)
            
            assert len(chunks) > 0
            assert all(chunk.content for chunk in chunks)
            assert all(chunk.metadata['file_type'] == 'text' for chunk in chunks)
            
        finally:
            temp_path.unlink()
    
    def test_processor_factory(self):
        """Test document processor factory."""
        # Test markdown file
        md_path = Path("test.md")
        processor = DocumentProcessorFactory.get_processor(md_path)
        assert isinstance(processor, MarkdownProcessor)
        
        # Test text file
        txt_path = Path("test.txt")
        processor = DocumentProcessorFactory.get_processor(txt_path)
        assert isinstance(processor, TextProcessor)
    
    def test_unsupported_file_type(self):
        """Test handling of unsupported file types."""
        with pytest.raises(Exception):  # Should raise DocumentProcessingError
            unsupported_path = Path("test.unsupported")
            DocumentProcessorFactory.get_processor(unsupported_path)
    
    def test_chunking_functionality(self):
        """Test text chunking with overlap."""
        processor = TextProcessor(chunk_size=20, chunk_overlap=5)
        
        long_text = "This is a very long text that needs to be chunked properly. " * 10
        
        metadata = {"test": "metadata"}
        chunks = processor.chunk_text(long_text, metadata)
        
        assert len(chunks) > 1
        assert all(chunk.content for chunk in chunks)
        
        # Check that chunks have overlap
        if len(chunks) > 1:
            # The end of first chunk should have some overlap with start of second
            first_chunk_end = chunks[0].content[-10:]
            second_chunk_start = chunks[1].content[:10]
            # There should be some overlap (not a perfect test but gives confidence)
            assert len(set(first_chunk_end.split()) & set(second_chunk_start.split())) > 0


if __name__ == "__main__":
    pytest.main([__file__])
