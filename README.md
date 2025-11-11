# ChatGPT Clone - Ollama + FAISS + LangChain

A professional ChatGPT-inspired chat application with AI capabilities powered by Ollama and FAISS vector database.

## 🎉 LATEST UPDATE - November 2025 ChatGPT Interface!

**✨ New Features:**
- ✅ **Conversation Buffer Memory** - AI remembers previous messages in your chat (last 10 messages)
- ✅ **Clean Thinking Indicator** - Simple animated dots like ChatGPT (no more progress bars)
- ✅ **Optimized Response Time** - 30-second timeout, better error messages
- ✅ **Web Search Integration** - Accessible via sidebar button, auto-triggers for current events
- ✅ **ChatGPT-Style UI** - Minimalist sidebar matching November 2025 design

**🎨 Interface:**
- **Header**: "ChatGPT" branding + current model display + "Change model" link
- **Sidebar**: New chat, Search, Upload Documents, Web Search buttons
- **Thinking**: Clean 3-dot animation (no loading bars)
- **Colors**: ChatGPT green (#10A37F) throughout

**🤖 AI Features:**
- **6 Ollama Models**: llama3.2, llama3.1, mistral, qwen2, phi3, gemma2
- **Conversation Memory**: Remembers last 10 exchanges per conversation
- **Web Search**: DuckDuckGo integration (no API key needed)
- **RAG**: Upload documents for context-aware answers
- **File Support**: Excel, PDF, Word, ZIP, HTML, Text, CSV, Markdown

**🔐 Authentication:**
- Username: `askan`
- Password: `askan`
- Session-based security with 24-hour expiry  

## 🎯 Features

- **ChatGPT-Inspired UI** - Pixel-perfect recreation of ChatGPT's November 2025 interface
- **Local AI with Ollama** - Run LLMs locally using Ollama (Llama 3.2, Mistral, etc.)
- **FAISS Vector Database** - Efficient similarity search for RAG (Retrieval Augmented Generation)
- **LangChain Integration** - Advanced LLM orchestration and chains
- **Real-time Streaming** - Server-sent events for streaming AI responses
- **Conversation Management** - Full conversation history with sidebar navigation
- **Model Selection** - Choose between different AI models and modes (Auto, Instant, Thinking, Pro)
- **Document Upload** - Upload and query your own documents using RAG

## 🛠️ Tech Stack

### Frontend
- **React** + **TypeScript** - Modern UI framework
- **Tailwind CSS** - Utility-first styling
- **Shadcn UI** - Beautiful component library
- **Wouter** - Lightweight routing

### Backend
- **Node.js** + **Express** - API server
- **Python** - AI/ML processing
- **Ollama** - Local LLM inference
- **FAISS** - Vector similarity search
- **LangChain** - LLM orchestration (Python)

## 📋 Prerequisites

1. **Node.js** (v18 or higher)
2. **Python** (v3.8 or higher)
3. **Ollama** - Download from [ollama.ai](https://ollama.ai)

## 🚀 Installation

### Step 1: Install Ollama

```bash
# macOS / Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Windows
# Download from https://ollama.ai/download
```

### Step 2: Pull AI Models

```bash
# Pull Llama 3.2 (recommended)
ollama pull llama3.2

# Optional: Pull embedding model for better RAG
ollama pull nomic-embed-text

# Optional: Other models
ollama pull mistral
ollama pull codellama
```

### Step 3: Install Python Dependencies

```bash
pip install requests numpy faiss-cpu
```

### Step 4: Install Node.js Dependencies

This project uses Replit's package manager, which has already installed all Node.js dependencies. If running locally:

```bash
npm install
```

## 🎮 Running the Application

### Start Ollama Server (Required)

```bash
# In a separate terminal, start Ollama
ollama serve
```

### Start the Application

```bash
npm run dev
```

The application will be available at `http://localhost:5000`

## 📖 Usage

### Basic Chat

1. Click "New chat" in the sidebar
2. Type your message in the input field
3. Press Enter or click the send button
4. The AI will stream its response in real-time

### Model Selection

Click the "ChatGPT 5" dropdown to select different modes:
- **Auto** - Balanced performance
- **Instant** - Fast responses
- **Thinking** - More thoughtful answers
- **Pro** - Research-grade responses

### Document Upload (RAG)

To enable document-based Q&A:

1. Prepare your documents as text files
2. Use the API endpoint to upload:

```bash
curl -X POST http://localhost:5000/api/documents/upload \
  -H "Content-Type: application/json" \
  -d '{"documents": ["Your document content here", "Another document"]}'
```

3. Ask questions about your documents in the chat

## 🔧 Configuration

### Change Ollama Model

Edit `server/ai/ollama_client.py`:

```python
self.model = "llama3.2"  # Change to mistral, codellama, etc.
```

### Adjust RAG Settings

Edit `server/ai/rag_chain.py`:

```python
self.top_k = 3  # Number of documents to retrieve
```

### Vector Database Location

Edit `server/ai/vector_store.py`:

```python
index_path: str = "data/faiss_index"  # Change storage location
```

## 🏗️ Project Structure

```
.
├── client/                  # React frontend
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── pages/          # Page components
│   │   └── lib/            # Utilities
│   └── index.html
├── server/                  # Node.js backend
│   ├── ai/                 # Python AI modules
│   │   ├── ollama_client.py      # Ollama integration
│   │   ├── vector_store.py       # FAISS vector database
│   │   ├── embeddings.py         # Embedding generation
│   │   ├── rag_chain.py          # RAG implementation
│   │   └── chat_handler.py       # Chat processing
│   ├── routes.ts           # API routes
│   └── index.ts            # Server entry point
├── shared/                  # Shared TypeScript types
└── README.md
```

## 🔌 API Endpoints

### POST /api/chat
Stream chat responses

**Request:**
```json
{
  "message": "What is machine learning?",
  "conversationId": "optional-id"
}
```

**Response:** Server-Sent Events (SSE) stream

### POST /api/documents/upload
Upload documents for RAG

**Request:**
```json
{
  "documents": ["Document 1 content", "Document 2 content"]
}
```

### GET /api/health
Health check

## 🐛 Troubleshooting

### Ollama Connection Error

**Problem:** "Error connecting to Ollama"

**Solution:**
1. Ensure Ollama is running: `ollama serve`
2. Check Ollama is accessible: `curl http://localhost:11434/api/tags`
3. Verify model is pulled: `ollama list`

### Python Module Not Found

**Problem:** "ModuleNotFoundError: No module named 'requests'"

**Solution:**
```bash
pip install requests numpy faiss-cpu
```

### Port Already in Use

**Problem:** "Port 5000 is already in use"

**Solution:**
```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9
```

## 🚧 Advanced Features

### Custom LangChain Chains

Create custom chains in `server/ai/rag_chain.py`:

```python
def custom_chain(self, input: str) -> str:
    # Your custom LangChain logic
    pass
```

### LangGraph Workflows

For complex multi-step workflows, implement LangGraph:

```python
from langgraph import Graph

graph = Graph()
# Define nodes and edges
```

### MCP Server Integration

Connect to Model Context Protocol servers for extended capabilities.

## 📝 Development

### Adding New Models

1. Pull model: `ollama pull <model-name>`
2. Update `ModelSelector.tsx` to add UI option
3. Modify `ollama_client.py` to use the model

### Customizing UI

Edit components in `client/src/components/`:
- `Sidebar.tsx` - Navigation sidebar
- `ChatMessage.tsx` - Message bubbles
- `ChatInput.tsx` - Input field
- `ModelSelector.tsx` - Model dropdown

## 📄 License

MIT License - Feel free to use for personal or commercial projects

## 🙏 Credits

- **Ollama** - Local LLM inference
- **FAISS** - Vector similarity search by Meta AI
- **LangChain** - LLM orchestration framework
- **ChatGPT** - UI/UX inspiration by OpenAI

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests.

## 📧 Support

For issues and questions, please create an issue on GitHub.

---

**Built with ❤️ using Ollama, FAISS, and LangChain**
