# AI Dialogue Agent

An intelligent dialogue system powered by LangChain, llama-cpp-python, and Weaviate, featuring RAG (Retrieval-Augmented Generation) capabilities with document understanding.

## 🚀 Features

- **Interactive Chat Interface**: Streamlit-based web UI for seamless conversations
- **RAG System**: Upload and query documents using vector similarity search
- **Multi-format Support**: Process Markdown, PDF, DOCX, and text files
- **Advanced Reranking**: Use Qwen reranker model for improved relevance
- **Weaviate Integration**: RESTful API for vector storage and GraphQL queries
- **Extensible Architecture**: Modular design for easy feature additions
- **Error Handling**: Comprehensive error management with detailed logging

## 🏗️ Architecture

```
d:/Greajent/
├── src/
│   ├── agents/           # Langchain agents (future expansion)
│   ├── models/           # LLM model configurations
│   │   └── llm_config.py # Llama-cpp-python integration
│   ├── rag/              # RAG components
│   │   ├── weaviate_client.py  # Weaviate integration
│   │   └── rag_system.py       # RAG orchestrator
│   ├── document_processing/    # File readers
│   │   └── processors.py       # Multi-format document processors
│   ├── ui/               # Streamlit components
│   │   └── streamlit_app.py    # Main UI application
│   ├── utils/            # Utilities and errors
│   │   └── errors.py     # Error handling patterns
│   └── config.py         # Configuration settings
├── gguf/                 # GGUF model files
├── docs/                 # Documentation (to be created)
├── tests/                # Test suites (to be created)
├── main.py               # Main entry point
└── requirements.txt      # Dependencies
```

## 🛠️ Installation

1. **Clone or download the project**
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Weaviate (optional but recommended):**
   ```bash
   # Using Docker
   docker run -d --name weaviate -p 8080:8080 \
     semitechnologies/weaviate:latest
   ```

4. **Configure environment (optional):**
   Create a `.env` file with custom settings:
   ```
   WEAVIATE_URL=http://localhost:8080
   MODEL_PATH=gguf/qwen3-Thinking-q8.gguf
   ```

## 🚀 Quick Start

1. **Run the application:**
   ```bash
   streamlit run main.py
   ```

2. **Initialize the system:**
   - Click "Initialize System" in the sidebar
   - Wait for models to load

3. **Upload documents:**
   - Use the file uploader in the sidebar
   - Supported formats: `.md`, `.txt`, `.pdf`, `.docx`

4. **Start chatting:**
   - Ask questions about your uploaded documents
   - The AI will use RAG to provide relevant answers

## 📋 Configuration

Key settings in `src/config.py`:

- **Model Paths**: Configure GGUF model locations
- **Weaviate Settings**: Database connection parameters
- **Chunk Settings**: Document processing parameters
- **UI Settings**: Streamlit interface customization

## 🔧 Development

### Project Guidelines

Follow the existing `.clinerules/project` guidelines:
- Use Python Pydantic patterns
- Implement repository pattern for data access
- Follow error handling patterns in `src/utils/errors.py`
- Create comprehensive documentation
- Write unit and integration tests

### Adding New Features

1. **Document Processors**: Extend `BaseProcessor` in `document_processing/processors.py`
2. **Models**: Add new model configurations in `models/llm_config.py`
3. **RAG Components**: Extend the RAG system in `rag/rag_system.py`

### Testing

Run tests with pytest:
```bash
pytest tests/
```

## 📚 Usage Examples

### Basic Chat
```
User: "What is machine learning?"
AI: "Machine learning is a subset of artificial intelligence..."
```

### Document Query (after uploading ML.pdf)
```
User: "What are the main types of machine learning?"
AI: "Based on the document you uploaded, there are three main types..."
```

### File Operations
The system supports reading and processing multiple file formats, with automatic chunking and vector storage.

## 🔍 Troubleshooting

### Common Issues

1. **Model Loading Errors**
   - Ensure GGUF files are in the correct location
   - Check file permissions
   - Verify model compatibility
