# ⚡ Quick Start Guide

## 📥 Download This Project

### From Replit (Easiest)

1. **Click the menu** (⋮) in the top-right corner
2. Select **"Download as zip"**
3. Extract the zip file on your computer
4. Open terminal in that folder

### Files You'll Get

```
chatgpt-clone/
├── client/          # React frontend
├── server/          # Node.js + Python backend
├── shared/          # Shared types
├── README.md        # Full documentation
├── SETUP_INSTRUCTIONS.md
├── DOWNLOAD_GUIDE.md
├── QUICK_START.md   # This file
└── package.json
```

## 🚀 Run in 3 Steps

### Step 1: Install Ollama

```bash
# macOS/Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Windows: Download from https://ollama.ai/download
```

### Step 2: Start Ollama & Pull Model

```bash
# Terminal 1: Start Ollama (keep running)
ollama serve

# Terminal 2: Pull AI model
ollama pull llama3.2
```

### Step 3: Run the App

```bash
# In the project folder
npm install
npm run dev
```

Open: **http://localhost:5000**

## ✨ Test New Features

### 1. File Upload

1. Click the **+** button
2. Upload a .txt or .md file
3. Ask: "What's in this document?"

### 2. Thinking Indicator

1. Type any question
2. Watch "Thinking..." with progress bar
3. See streaming response

### 3. No More Duplicate Conversations

- Fixed! Each query creates only ONE conversation

## 📝 What's Included

### ✅ All Features Working

- ChatGPT-style sidebar navigation
- Model selector dropdown  
- File upload (+ button) for RAG
- Thinking indicator with animation
- Streaming AI responses
- Conversation history
- Search chats
- Projects organization

### ✅ Complete Backend

- Python AI modules (Ollama + FAISS)
- RAG implementation
- Vector embeddings
- Document processing
- Streaming API

### ✅ Professional Code

- TypeScript + React
- Clean component structure
- Error handling
- Type safety
- Complete documentation

## 🎯 Usage Examples

### Chat with AI

```
User: "Explain quantum computing"
[Thinking... indicator appears]
AI: [Streams response word by word]
```

### Upload & Query Documents

```
1. Click + button
2. Upload "my_notes.txt"
3. Ask: "Summarize the key points"
4. AI uses FAISS to find relevant parts
```

### Change AI Model

```bash
ollama pull mistral  # Faster model
```

Then edit `server/ai/chat_handler.py`:
```python
"model": "mistral"
```

## 🔧 Requirements

- **Node.js** 18+ (for frontend/API)
- **Python** 3.8+ (for AI processing)
- **Ollama** (for local LLMs)

## 📚 Documentation

- **README.md** - Complete feature list & API docs
- **SETUP_INSTRUCTIONS.md** - Detailed setup guide
- **DOWNLOAD_GUIDE.md** - Download & troubleshooting
- **QUICK_START.md** - This file (fastest start)

## 🐛 Issues?

### Ollama not connecting
```bash
ollama serve  # Make sure this is running
```

### Python errors
```bash
pip3 install requests numpy faiss-cpu
```

### Port 5000 in use
```bash
lsof -ti:5000 | xargs kill -9
npm run dev
```

## 🎉 You're Ready!

Your ChatGPT clone with:
- ✅ Local AI (Ollama)
- ✅ Vector search (FAISS)
- ✅ File upload
- ✅ Streaming responses
- ✅ Thinking indicator
- ✅ Perfect ChatGPT UI

Enjoy! 🚀
