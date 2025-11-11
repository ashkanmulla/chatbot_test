# Setup Instructions - ChatGPT Clone

## Quick Start Guide

Follow these steps to get your ChatGPT clone running with Ollama and FAISS.

## Prerequisites Installation

### 1. Install Ollama

#### macOS
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

#### Linux
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

#### Windows
1. Download the installer from https://ollama.ai/download
2. Run the installer
3. Ollama will run automatically

### 2. Install Python Dependencies

```bash
# Install required Python packages
pip3 install requests numpy faiss-cpu

# Optional: For better embeddings
pip3 install sentence-transformers
```

### 3. Verify Node.js Installation

```bash
node --version  # Should be v18 or higher
npm --version
```

## Ollama Setup

### 1. Start Ollama Server

Open a terminal and run:

```bash
ollama serve
```

Keep this terminal open - Ollama needs to run in the background.

### 2. Pull AI Models

In a new terminal:

```bash
# Essential: Main chat model (3.7GB)
ollama pull llama3.2

# Optional but recommended: Embedding model for RAG (274MB)
ollama pull nomic-embed-text

# Optional: Other models
ollama pull mistral        # Alternative chat model
ollama pull codellama      # For coding assistance
ollama pull phi            # Lightweight model
```

### 3. Verify Ollama Installation

```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# Should return JSON with your installed models
```

## Application Setup

### 1. Install Dependencies (if not already done)

```bash
npm install
```

### 2. Create Data Directory

```bash
mkdir -p data
```

This is where FAISS will store vector embeddings.

### 3. Make Python Scripts Executable

```bash
chmod +x server/ai/chat_handler.py
```

## Running the Application

### Terminal 1: Start Ollama (if not already running)

```bash
ollama serve
```

### Terminal 2: Start the Application

```bash
npm run dev
```

The application will start on `http://localhost:5000`

## Testing the Setup

### 1. Test Ollama Connection

```bash
curl -X POST http://localhost:11434/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "model": "llama3.2",
    "prompt": "Hello, how are you?",
    "stream": false
  }'
```

You should receive a JSON response with an AI-generated answer.

### 2. Test the Chat Interface

1. Open http://localhost:5000 in your browser
2. Click "New chat"
3. Type a message: "Hello, introduce yourself"
4. Press Enter
5. You should see a streaming response from the AI

## Configuration Options

### Change Default Model

Edit `server/ai/ollama_client.py`:

```python
class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.model = "llama3.2"  # ← Change this
```

Available models:
- `llama3.2` - Balanced performance (recommended)
- `mistral` - Fast and efficient
- `codellama` - Best for coding
- `phi` - Lightweight, faster responses

### Configure RAG Settings

Edit `server/ai/rag_chain.py`:

```python
class RAGChain:
    def __init__(self, ...):
        # ...
        self.top_k = 3  # ← Number of documents to retrieve
```

### Adjust Embedding Dimension

Edit `server/ai/vector_store.py`:

```python
class FAISSVectorStore:
    def __init__(self, embedding_dim: int = 384):  # ← Change dimension
```

Common dimensions:
- 384 - MiniLM (default)
- 768 - BERT
- 1536 - OpenAI embeddings

## Using RAG (Document Q&A)

### 1. Prepare Your Documents

Create a file `upload_docs.py`:

```python
import requests

documents = [
    "Machine learning is a subset of artificial intelligence...",
    "Deep learning uses neural networks with multiple layers...",
    "Natural language processing enables computers to understand text..."
]

response = requests.post(
    "http://localhost:5000/api/documents/upload",
    json={"documents": documents}
)

print(response.json())
```

### 2. Upload Documents

```bash
python3 upload_docs.py
```

### 3. Query Your Documents

Open the chat interface and ask questions about your documents:
- "What is machine learning?"
- "Explain deep learning"
- "How does NLP work?"

The AI will use your documents as context for answering.

## Performance Optimization

### Speed Up Responses

1. **Use a smaller model:**
   ```bash
   ollama pull phi  # Much faster than llama3.2
   ```

2. **Reduce context window:**
   Edit chat_handler.py to add:
   ```python
   payload = {
       "model": "llama3.2",
       "prompt": message,
       "stream": True,
       "options": {
           "num_ctx": 2048  # Reduce from default 4096
       }
   }
   ```

### Improve Answer Quality

1. **Use a larger model:**
   ```bash
   ollama pull llama3.2:70b  # Better quality, slower
   ```

2. **Adjust temperature:**
   ```python
   payload = {
       "options": {
           "temperature": 0.7  # 0=deterministic, 1=creative
       }
   }
   ```

## Troubleshooting

### Issue: "Connection refused" error

**Cause:** Ollama server not running

**Solution:**
```bash
# Start Ollama
ollama serve
```

### Issue: "Model not found"

**Cause:** Model not downloaded

**Solution:**
```bash
ollama pull llama3.2
```

### Issue: Slow responses

**Causes:**
1. Large model on slow hardware
2. Long context window

**Solutions:**
1. Use a smaller model: `ollama pull phi`
2. Reduce num_ctx in chat_handler.py
3. Close other applications

### Issue: Python module not found

**Cause:** Missing dependencies

**Solution:**
```bash
pip3 install requests numpy faiss-cpu
```

### Issue: Port 5000 already in use

**Solution:**
```bash
# Find and kill the process
lsof -ti:5000 | xargs kill -9

# Or change port in server/index.ts
```

## Advanced Setup

### GPU Acceleration (NVIDIA only)

1. Install CUDA toolkit
2. Install faiss-gpu instead of faiss-cpu:
   ```bash
   pip3 uninstall faiss-cpu
   pip3 install faiss-gpu
   ```

### Custom Embeddings

Install sentence-transformers:

```bash
pip3 install sentence-transformers
```

Edit `server/ai/embeddings.py` to use better models.

### Production Deployment

1. **Use environment variables:**
   ```bash
   export OLLAMA_URL=http://your-server:11434
   export FAISS_INDEX_PATH=/var/data/faiss
   ```

2. **Run with PM2:**
   ```bash
   npm install -g pm2
   pm2 start npm -- run dev
   ```

3. **Use nginx reverse proxy:**
   ```nginx
   location / {
       proxy_pass http://localhost:5000;
   }
   ```

## Next Steps

1. ✅ Test basic chat functionality
2. ✅ Upload sample documents
3. ✅ Try different models
4. ✅ Customize the UI
5. ✅ Add your own data

## Support

If you encounter issues:
1. Check Ollama is running: `curl http://localhost:11434/api/tags`
2. Verify models are installed: `ollama list`
3. Check application logs in the terminal
4. Review the README.md for more details

Happy coding! 🚀
