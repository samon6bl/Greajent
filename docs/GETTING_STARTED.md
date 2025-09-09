# Getting Started Guide

## 🚀 Quick Start Guide

### 1. System Requirements
- Python 3.8+
- 8GB+ RAM (16GB recommended for larger models)
- Weaviate server (optional but recommended)

### 2. Installation

```bash
# Clone the project
git clone <your-repo-url>
cd ai-dialogue-agent

# Install dependencies (including pydantic-settings fix)
pip install -r requirements.txt

# Optional: Set up Weaviate with Docker
docker run -d --name weaviate -p 8080:8080 \
  semitechnologies/weaviate:latest
```

### 3. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit configuration as needed
nano .env
```

### 4. Verify Installation

```bash
# Run system test
python test_system.py

# Expected output:
# ✅ Configuration loaded successfully
# 📁 Model path: gguf/qwen3-Thinking-q8.gguf
# 🔍 Supported file types: ['.md', '.txt', '.pdf', '.docx']
# ✅ Processor factory working: MarkdownProcessor
# ✅ Error handling system ready
# ✅ RAG system imported successfully
# 🎉 Basic system check completed!
# 🚀 You can now run: streamlit run main.py
```

### 5. Launch Application

```bash
# Start the Streamlit app
streamlit run main.py
```

## 📖 Usage Instructions

### First Time Setup
1. **Initialize System**: Click "Initialize System" in the sidebar
2. **Upload Documents**: Use the file uploader to add your documents
3. **Start Chatting**: Ask questions about your uploaded content

### Document Upload
- **Supported Formats**: Markdown (.md), Text (.txt), PDF (.pdf), Word (.docx)
- **Processing**: Documents are automatically chunked and embedded
- **Storage**: Vector embeddings are stored in Weaviate for fast retrieval

### Chat Interface
- **Natural Language**: Ask questions in plain English
- **Context-Aware**: Responses are based on your uploaded documents
- **Reranking**: Advanced relevance scoring for better results

## 🔧 Advanced Configuration

### Model Settings
Edit `src/config.py` or use environment variables:

```bash
# Model configuration
export MODEL_PATH="gguf/your-model.gguf"
export MAX_TOKENS=4096
export TEMPERATURE=0.7

# Weaviate configuration
export WEAVIATE_URL="http://localhost:8080"
export WEAVIATE_CLASS_NAME="Document"

# Processing parameters
export CHUNK_SIZE=1000
export CHUNK_OVERLAP=200
```

### Performance Tuning
- **GPU Acceleration**: Set `n_gpu_layers=-1` for automatic GPU detection
- **Batch Processing**: Adjust `batch.batch_size` for optimal performance
- **Memory Management**: Tune `n_ctx` based on available RAM

## 🐛 Troubleshooting

### Common Issues

#### Model Loading Failed
```bash
# Check model file exists
ls -la gguf/
# Verify model compatibility
file gguf/qwen3-Thinking-q8.gguf
```

#### Weaviate Connection Error
```bash
# Check Weaviate status
curl http://localhost:8080/v1/.well-known/ready

# Restart Weaviate
docker restart weaviate
```

#### Memory Issues
```bash
# Reduce context window
export MAX_TOKENS=2048

# Use smaller batch sizes
export CHUNK_SIZE=500
```

### Debug Mode
```python
# Enable verbose logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Run with debug output
streamlit run main.py --logger.level=debug
```

## 📚 Documentation Links

- **[Project Overview](PROJECT_OVERVIEW.md)** - Complete architecture and features
- **[Dependency Usage](DEPENDENCY_USAGE.md)** - Detailed API documentation
- **[System Architecture](../README.md)** - Installation and setup guide

## 🎯 Next Steps

### For Development
1. **Add New Features**: Extend document processors in `src/document_processing/`
2. **Customize Models**: Modify model configurations in `src/models/`
3. **Enhance UI**: Update Streamlit components in `src/ui/`

### For Production
1. **Deploy Weaviate**: Set up production Weaviate cluster
2. **Model Serving**: Consider dedicated model inference servers
3. **Monitoring**: Implement comprehensive logging and metrics

## 📞 Support

- **Issues**: Report bugs via GitHub issues
- **Documentation**: Check the comprehensive docs in the `docs/` folder
- **Community**: Join discussions in the project repository

---

**🎉 Congratulations! Your AI Dialogue Agent is ready to use!**

Start exploring the capabilities of your RAG-powered AI assistant. Upload documents, ask questions, and experience the power of local LLM inference combined with vector search technology.
