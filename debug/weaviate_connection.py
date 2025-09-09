#!/usr/bin/env python3
"""Debug script to test Weaviate connection."""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import settings
from src.rag.weaviate_client import WeaviateManager
import weaviate

def test_weaviate_connection():
    """Test Weaviate connection step by step."""
    print("=== Weaviate Connection Debug ===")
    print(f"WEAVIATE_URL: {settings.WEAVIATE_URL}")
    print(f"WEAVIATE_CLASS_NAME: {settings.WEAVIATE_CLASS_NAME}")
    
    try:
        # Test direct connection
        print("\n1. Testing direct Weaviate client connection...")
        client = weaviate.Client(
            url=settings.WEAVIATE_URL,
            timeout_config=(5, 60)
        )
        print("✓ Direct client created successfully")
        
        # Test is_ready
        print("\n2. Testing is_ready()...")
        is_ready = client.is_ready()
        print(f"✓ is_ready() returned: {is_ready}")
        
        # Test schema operations
        print("\n3. Testing schema operations...")
        try:
            schema = client.schema.get()
            print(f"✓ Schema retrieved successfully")
            print(f"   Classes: {[cls['class'] for cls in schema.get('classes', [])]}")
        except Exception as e:
            print(f"✗ Schema retrieval failed: {e}")
        
        # Test with our manager
        print("\n4. Testing WeaviateManager...")
        manager = WeaviateManager()
        print(f"✓ Manager client status: {manager.client is not None}")
        
        if manager.client:
            print(f"   Client is ready: {manager.client.is_ready()}")
            try:
                count = manager.get_document_count()
                print(f"   Document count: {count}")
            except Exception as e:
                print(f"   Document count failed: {e}")
        
        print("\n=== Connection Test Complete ===")
        
    except Exception as e:
        print(f"\n✗ Connection failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_weaviate_connection()
