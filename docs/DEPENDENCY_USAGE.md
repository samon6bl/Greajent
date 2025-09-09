# Dependency Usage Documentation

This document provides detailed information about the new package dependencies used in the AI Dialogue Agent project, including their latest usage patterns and best practices.

## 🚀 Key Dependencies Overview

### 1. Weaviate Python Client (`weaviate-client==3.26.2`)

**Purpose**: Vector database for RAG (Retrieval-Augmented Generation) system

**Latest Usage Patterns**:

#### Basic Client Initialization
```python
import weaviate
from weaviate.util import generate_uuid5

# Modern initialization with timeout configuration
client = weaviate.Client(
    url='http://localhost:8080',
    timeout_config=(5, 60)  # (connect timeout, read timeout)
)

# Check connection status
if not client.is_ready():
    raise Exception("Weaviate server is not ready")
```

#### Schema Creation (Modern Approach)
```python
# Define schema with comprehensive property configuration
schema = {
    "class": "Document",
    "description": "Document chunks for RAG system",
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
            "name": "chunk_id",
            "dataType": ["int"],
            "description": "Chunk ID within the document"
        }
    ]
}

# Create class with error handling
if not client.schema.exists("Document"):
    client.schema.create_class(schema)
```

#### Batch Operations (Recommended Pattern)
```python
# Modern batching with context manager
with client.batch as batch:
    batch.batch_size = 100  # Optimal batch size
    
    for chunk in document_chunks:
        # Generate consistent UUID based on content
        chunk_id = f"{chunk['metadata']['file_path']}_{chunk['chunk_id']}"
        uuid = generate_uuid5(chunk_id)
        
        # Prepare properties
        properties = {
            "content": chunk["content"],
            "file_name": chunk["metadata"]["file_name"],
            "chunk_id": chunk["chunk_id"]
        }
        
        # Add to batch
        batch.add_data_object(
            data_object=properties,
            class_name="Document",
            uuid=uuid
        )
```

#### GraphQL Queries with Near Text Search
```python
# Modern GraphQL query with near text search
graphql_query = f"""
{{
    Get {{
        Document(
            nearText: {{
                concepts: ["{query_text}"]
                certainty: {certainty_threshold}
            }}
            limit: {limit}
        ) {{
            content
            file_name
            chunk_id
            _additional {{
                certainty
                id
            }}
        }}
    }}
}}
"""

result = client.query.raw(graphql_query)
documents = result.get("data", {}).get("Get", {}).get("Document", [])
```

#### Advanced Filtering and Pagination
```python
# Modern filtering with method chaining
from weaviate.gql.get import GetBuilder

query = client.query.get(
    "Document", 
    ["content", "file_name", "chunk_id"]
).with_where({
    "path": ["file_name"],
    "operator": "Equal",
    "valueString": target_file
}).with_limit(10).with_offset(0)  # Pagination support

result = query.do()
```

### 2. llama-cpp-python (`llama-cpp-python==0.2.90`)

**Purpose**: Local LLM inference using GGUF models

**Latest Usage Patterns**:

#### Basic Model Loading
```python
from llama_cpp import Llama

# Modern initialization with comprehensive parameters
llm = Llama(
    model_path="gguf/qwen3-Thinking-q8.gguf",
    n_ctx=4096,           # Context window size
    n_gpu_layers=0,       # GPU layers (0 for CPU-only)
    n_batch=512,          # Batch size for processing
    verbose=False,        # Suppress verbose output
    seed=-1,              # Random seed (-1 for random)
)

# Text generation with modern parameters
response = llm(
    prompt="Q: What is machine learning? A:",
    max_tokens=256,       # Maximum tokens to generate
    temperature=0.7,      # Sampling temperature
    top_p=0.95,          # Nucleus sampling parameter
    top_k=40,            # Top-k sampling parameter
    repeat_penalty=1.1,    # Repetition penalty
    stop=["Q:", "\n"],     # Stop sequences
    echo=False             # Whether to echo the prompt
)

print(response["choices"][0]["text"])
```

#### LangChain Integration
```python
from langchain.llms.base import LLM
from langchain.callbacks.manager import CallbackManagerForLLMRun
from typing import Optional, List, Dict, Any

class LlamaCppLLM(LLM):
    """Custom LLM wrapper for llama-cpp-python with LangChain compatibility."""
    
    model_path: str
    temperature: float = 0.7
    max_tokens: int = 256
    top_p: float = 0.95
    top_k: int = 40
    
    _llm: Optional[Llama] = None
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._llm = Llama(
            model_path=self.model_path,
            n_ctx=4096,
            verbose=False
        )
    
    @property
    def _llm_type(self) -> str:
        return "llama-cpp"
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs
    ) -> str:
        """Generate response with LangChain compatibility."""
        response = self._llm(
            prompt,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            top_p=self.top_p,
            top_k=self.top_k,
            stop=stop,
            echo=False
        )
        return response["choices"][0]["text"].strip()
```

### 3. LangChain Integration (`langchain==0.3.0`, `langchain-community==0.3.0`, `langchain-core==0.3.0`)

**Purpose**: Agent orchestration and chain management

**Latest Usage Patterns**:

#### Custom LLM Integration
```python
from langchain.llms.base import LLM
from langchain.callbacks.manager import CallbackManagerForLLMRun
from typing import Optional, List, Dict, Any

class CustomLlamaLLM(LLM):
    """Custom LLM wrapper for local model integration."""
    
    model_path: str
    temperature: float = 0.7
    max_tokens: int = 512
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs
    ) -> str:
        # Implementation for local model inference
        return generated_text
    
    @property
    def _identifying_params(self) -> Dict[str, Any]:
        return {
            "model_path": self.model_path,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
```

#### RAG Chain Implementation
```python
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate

# Custom prompt template for RAG
prompt_template = """Based on the following context, please answer the question:

Context:
{context}

Question: {question}

Please provide a comprehensive answer based on the context above."""

PROMPT = PromptTemplate(
    template=prompt_template,
    input_variables=["context", "question"]
)

# Create RAG chain
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=vector_store.as_retriever(),
    chain_type_kwargs={"prompt": PROMPT}
)
```

### 4. Streamlit Interface (`streamlit==1.38.0`)

**Purpose**: Web-based user interface

**Latest Usage Patterns**:

#### Modern Streamlit App Structure
```python
import streamlit as st
from pathlib import Path

# Page configuration with modern settings
st.set_page_config(
    page_title="AI Dialogue Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/your-repo',
        'Report a bug': 'https://github.com/your-repo/issues',
        'About': '# AI Dialogue Agent\nPowered by LangChain and Weaviate'
    }
)

# Session state management
if "messages" not in st.session_state:
    st.session_state.messages = []
if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []

# Modern chat interface with chat elements
st.header("💬 Chat with AI Assistant")

# Display chat messages using modern chat elements
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input with modern API
if prompt := st.chat_input("Ask a question or start a conversation..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate and display AI response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = generate_ai_response(prompt)
        st.markdown(response)
    
    # Add AI response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})
```

#### Advanced Streamlit Features
```python
# Sidebar with modern components
with st.sidebar:
    st.header("📁 Document Management")
    
    # File uploader with type filtering
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=[".md", ".txt", ".pdf", ".docx"],
        help="Upload documents to enhance the AI's knowledge base",
        accept_multiple_files=False
    )
    
    # Progress tracking
    if st.button("Process File"):
        with st.status("Processing document...", expanded=True) as status:
            st.write("Uploading file...")
            # File processing logic
            st.write("Extracting content...")
            # Content extraction
            st.write("Creating embeddings...")
            # Embedding creation
            status.update(label="Processing complete!", state="complete", expanded=False)
```
