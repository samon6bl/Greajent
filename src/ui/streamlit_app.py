"""Main Streamlit application for the AI Dialogue Agent."""

import streamlit as st
from pathlib import Path
import tempfile
from typing import List, Dict, Any
from loguru import logger

from src.config import settings
from src.models.llm_config import model_manager
from src.rag.rag_system import rag_system
from src.utils.errors import AIAgentError


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "uploaded_files" not in st.session_state:
        st.session_state.uploaded_files = []
    if "system_initialized" not in st.session_state:
        st.session_state.system_initialized = False


def initialize_system():
    """Initialize the AI system components."""
    try:
        with st.spinner("Initializing AI models..."):
            model_manager.initialize_models()
        
        with st.spinner("Connecting to vector database..."):
            # Weaviate manager is already initialized in the import
            pass
        
        st.session_state.system_initialized = True
        st.success("System initialized successfully!")
        
    except Exception as e:
        st.error(f"Failed to initialize system: {str(e)}")
        logger.error(f"System initialization failed: {e}")


def handle_file_upload(uploaded_file):
    """Handle file upload and processing."""
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=uploaded_file.name) as tmp_file:
            tmp_file.write(uploaded_file.getbuffer())
            tmp_path = Path(tmp_file.name)
        
        # Process and upload to RAG system
        with st.spinner(f"Processing {uploaded_file.name}..."):
            success = rag_system.upload_document(tmp_path)
            
            if success:
                st.session_state.uploaded_files.append(uploaded_file.name)
                st.success(f"Successfully uploaded and processed {uploaded_file.name}")
            else:
                st.error(f"Failed to process {uploaded_file.name}")
        
        # Clean up temporary file
        tmp_path.unlink(missing_ok=True)
        
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        logger.error(f"File upload error: {e}")


def generate_ai_response(user_input: str) -> str:
    """Generate AI response using RAG system."""
    try:
        # Query relevant documents
        with st.spinner("Searching relevant documents..."):
            relevant_docs = rag_system.query_documents(
                query=user_input,
                top_k=5,
                rerank=True
            )
        
        # Generate response
        with st.spinner("Generating response..."):
            response = rag_system.generate_response(
                query=user_input,
                context_docs=relevant_docs
            )
        
        return response
        
    except Exception as e:
        error_msg = f"Error generating response: {str(e)}"
        logger.error(f"Response generation error: {e}")
        return error_msg


def main():
    """Main Streamlit application."""
    # Page configuration
    st.set_page_config(
        page_title=settings.PAGE_TITLE,
        page_icon=settings.PAGE_ICON,
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    initialize_session_state()
    
    # Title and description
    st.title(f"{settings.PAGE_ICON} {settings.PAGE_TITLE}")
    st.markdown("### AI-powered dialogue with document understanding")
    
    # Sidebar
    with st.sidebar:
        st.header("📁 Document Management")
        
        # System status
        if st.session_state.system_initialized:
            st.success("✅ System Ready")
            try:
                stats = rag_system.get_system_stats()
                st.metric("Total Documents", stats.get("total_documents", 0))
            except:
                st.metric("Total Documents", "N/A")
        else:
            st.warning("⚠️ System Not Initialized")
            if st.button("Initialize System"):
                initialize_system()
        
        st.divider()
        
        # File upload
        st.subheader("Upload Documents")
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=settings.SUPPORTED_FILE_TYPES,
            help="Upload documents to enhance the AI's knowledge base"
        )
        
        if uploaded_file is not None:
            if st.button("Process File"):
                handle_file_upload(uploaded_file)
        
        st.divider()
        
        # Uploaded files list
        if st.session_state.uploaded_files:
            st.subheader("Processed Files")
            for file_name in st.session_state.uploaded_files:
                st.text(f"📄 {file_name}")
    
    # Main chat interface
    if not st.session_state.system_initialized:
        st.warning("⚠️ Please initialize the system first using the sidebar.")
        st.info("Click 'Initialize System' in the sidebar to get started.")
        return
    
    # Chat interface
    st.header("💬 Chat with AI Assistant")
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask a question or start a conversation..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate and display AI response
        with st.chat_message("assistant"):
            response = generate_ai_response(prompt)
            st.markdown(response)
        
        # Add AI response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response})
    
    # Footer
    st.divider()
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <small>AI Dialogue Agent - Powered by LangChain, Llama-cpp-python, and Weaviate</small>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
