#!/usr/bin/env python3
"""Simple system test script."""

import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

def test_basic_functionality():
    """Test basic system functionality."""
    print("🧪 Testing AI Dialogue Agent System...")
    
    try:
        # Test configuration
        from src.config import settings
        print(f"✅ Configuration loaded successfully")
        print(f"📁 Model path: {settings.MODEL_PATH}")
        print(f"🔍 Supported file types: {settings.SUPPORTED_FILE_TYPES}")
        
        # Test document processing
        from src.document_processing.processors import DocumentProcessorFactory
        processor = DocumentProcessorFactory.get_processor(Path('test.md'))
        print(f"✅ Processor factory working: {type(processor).__name__}")
        
        # Test error handling
        from src.utils.errors import AIAgentError, ModelError
        print(f"✅ Error handling system ready")
        
        # Test RAG system imports
        from src.rag.rag_system import rag_system
        print(f"✅ RAG system imported successfully")
        
        print("\n🎉 Basic system check completed!")
        print("🚀 You can now run: streamlit run main.py")
        
    except Exception as e:
        print(f"❌ System test failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = test_basic_functionality()
    sys.exit(0 if success else 1)
