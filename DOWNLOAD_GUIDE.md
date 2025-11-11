# Download & Setup Guide

## 📥 How to Download This Project

### Method 1: Download from Replit

1. Click the **three dots** (⋮) in the top-right of Replit
2. Select **"Download as zip"**
3. Extract the zip file to your computer

### Method 2: Clone via Git

```bash
# If this is a Git repository
git clone <your-repo-url>
cd chatgpt-clone
```

## 🚀 Complete Setup (After Download)

### Step 1: Install Prerequisites

#### Install Node.js (v18+)
```bash
# Check if installed
node --version

# If not installed:
# macOS: brew install node
# Windows: https://nodejs.org/
# Linux: sudo apt install nodejs npm
```

#### Install Python 3.8+
```bash
# Check if installed
python3 --version

# If not installed:
# macOS: brew install python3
# Windows: https://python.org/
# Linux: sudo apt install python3 python3-pip
```

#### Install Ollama
```bash
# macOS / Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Windows
# Download from https://ollama.ai/download
```

### Step 2: Install Dependencies

```bash
# Install Node.js dependencies
npm install

# Install Python dependencies
pip3 install requests numpy faiss-cpu
```

### Step 3: Setup Ollama

```bash
# Start Ollama server (keep this running)
ollama serve

# In a new terminal, pull the model
ollama pull llama3.2

# Optional: Pull embedding model for better RAG
ollama pull nomic-embed-text
```

### Step 4: Run the Application

```bash
# Make sure Ollama is running in another terminal
# Then start the app:
npm run dev
```

The app will be available at: **http://localhost:5000**

## ✨ New Features Added

### 1. File Upload (+ Button)
- Click the **+** button in the input field
- Upload: `.txt`, `.pdf`, `.md`, `.csv` files
- Max size: 10MB
- Files are added to FAISS vector database
- Ask questions about your documents!

### 2. Thinking Indicator
- Shows "Thinking..." with animated progress bar
- Appears before AI starts responding
- Just like ChatGPT's thinking mode

### 3. Streaming Responses
- Real-time token-by-token responses
- Smooth animation as AI types
- Server-Sent Events (SSE) technology

### 4. Fixed Bugs
- ✅ No more multiple conversations being created
- ✅ Single conversation per query
- ✅ Proper conversation management

## 📁 Project Structure

```
chatgpt-clone/
├── client/                    # Frontend (React + TypeScript)
│   ├── src/
│   │   ├── components/       # UI Components
│   │   │   ├── ChatInterface.tsx      # Main chat
│   │   │   ├── Sidebar.tsx            # Navigation
│   │   │   ├── ChatMessageNew.tsx     # Messages
│   │   │   ├── ChatInputNew.tsx       # Input field (with file upload)
│   │   │   ├── ThinkingIndicator.tsx  # Thinking animation
│   │   │   ├── ModelSelector.tsx      # Model dropdown
│   │   │   └── examples/              # Component examples
│   │   ├── pages/            # Page components
│   │   └── lib/              # Utilities
│   └── index.html
│
├── server/                    # Backend (Node.js + Python)
│   ├── ai/                   # Python AI modules
│   │   ├── ollama_client.py       # Ollama integration
│   │   ├── vector_store.py        # FAISS database
│   │   ├── embeddings.py          # Embedding generator
│   │   ├── rag_chain.py           # RAG implementation
│   │   └── chat_handler.py        # Chat processor
│   ├── routes.ts             # API endpoints
│   └── index.ts              # Server entry
│
├── shared/                    # Shared TypeScript types
│   └── schema.ts
│
├── data/                      # FAISS index storage (created automatically)
│
├── README.md                  # Complete documentation
├── SETUP_INSTRUCTIONS.md      # Detailed setup guide
├── DOWNLOAD_GUIDE.md          # This file
└── package.json               # Node.js dependencies
```

## 🔧 Usage Examples

### Basic Chat

1. Type your message in the input field
2. Press Enter or click send
3. Watch the "Thinking..." indicator
4. See the AI response stream in real-time

### Upload Documents (RAG)

1. Click the **+** button
2. Select a .txt, .pdf, .md, or .csv file
3. File is uploaded to FAISS vector database
4. Ask questions like: "What's in the document?"
5. AI will use your document as context

### Example RAG Workflow

```bash
# 1. Upload a file via the UI (click +)
# 2. Then ask questions:

User: "What are the main topics in the document?"
AI: [Uses FAISS to retrieve relevant sections]

User: "Explain the second paragraph"
AI: [Retrieves that specific section and explains]
```

### Change AI Model

```bash
# Pull different models
ollama pull mistral      # Faster, lighter
ollama pull codellama    # Best for code
ollama pull phi          # Very fast

# Edit server/ai/ollama_client.py
self.model = "mistral"  # Change this line
```

## 🎨 Customization

### Change Colors

Edit `client/src/index.css`:

```css
--primary: 171 77% 34%;  /* ChatGPT green */
```

### Modify UI Components

All components are in `client/src/components/`:
- `Sidebar.tsx` - Left navigation
- `ChatMessageNew.tsx` - Message bubbles
- `ChatInputNew.tsx` - Input field
- `ThinkingIndicator.tsx` - Thinking animation

### Configure RAG Settings

Edit `server/ai/rag_chain.py`:

```python
self.top_k = 3  # Number of documents to retrieve
```

## 🐛 Troubleshooting

### Issue: "Ollama connection failed"

**Solution:**
```bash
# Make sure Ollama is running
ollama serve

# Check if it's accessible
curl http://localhost:11434/api/tags
```

### Issue: "Module not found"

**Solution:**
```bash
# Install Node.js dependencies
npm install

# Install Python dependencies
pip3 install requests numpy faiss-cpu
```

### Issue: File upload not working

**Solution:**
- Check file type (.txt, .pdf, .md, .csv only)
- Check file size (max 10MB)
- Check browser console for errors (F12)

### Issue: Multiple conversations being created

**Solution:** This has been fixed! Update to the latest code.

## 📊 Performance Tips

### Faster Responses

```bash
# Use a smaller model
ollama pull phi

# Edit chat_handler.py to use it
model: "phi"
```

### Better Quality

```bash
# Use a larger model
ollama pull llama3.2:70b

# Edit chat_handler.py
model: "llama3.2:70b"
```

### GPU Acceleration

```bash
# Uninstall CPU version
pip3 uninstall faiss-cpu

# Install GPU version (NVIDIA only)
pip3 install faiss-gpu
```

## 🔐 Security

- ✅ 100% local - no data sent to external servers
- ✅ No API keys required
- ✅ Complete privacy
- ✅ All processing on your machine

## 📚 Documentation Files

1. **README.md** - Complete project overview
2. **SETUP_INSTRUCTIONS.md** - Detailed setup steps
3. **DOWNLOAD_GUIDE.md** - This file
4. **replit.md** - Project architecture

## 🆘 Getting Help

1. Check README.md for complete documentation
2. Review SETUP_INSTRUCTIONS.md for setup help
3. Check Ollama docs: https://ollama.ai/docs
4. Check FAISS docs: https://github.com/facebookresearch/faiss

## ✅ Testing Checklist

After setup, verify everything works:

- [ ] App starts on http://localhost:5000
- [ ] Can create new chat
- [ ] Can send a message
- [ ] See "Thinking..." indicator
- [ ] See streaming response
- [ ] Can upload a file (+ button)
- [ ] Can ask questions about uploaded file
- [ ] Model selector dropdown works
- [ ] Sidebar navigation works
- [ ] Search chats works

## 🎯 Next Steps

1. ✅ Download the project
2. ✅ Install prerequisites (Node, Python, Ollama)
3. ✅ Run `npm install` and `pip install`
4. ✅ Start Ollama: `ollama serve`
5. ✅ Pull model: `ollama pull llama3.2`
6. ✅ Start app: `npm run dev`
7. ✅ Test all features
8. 🎉 Enjoy your ChatGPT clone!

---

**Need Help?** Check the other documentation files or Ollama's official docs.

**Happy Coding!** 🚀
