# 🚀 PulseAI Chatbot - Simple Local Setup (3 Steps!)

## Prerequisites
- **Docker Desktop** installed and running
- **VS Code** (or any code editor)
- **Terminal** access

## 3-Step Setup

### Step 1: Download and Extract
```bash
# Extract the project zip to your desired folder
cd /path/to/extracted/pulseai-chatbot
```

### Step 2: Start with Docker
```bash
# Start everything with one command
docker-compose up --build
```

**What happens:**
- ✅ Downloads Ollama (local AI)
- ✅ Pulls Llama 3.2 model
- ✅ Starts Node.js backend
- ✅ Initializes SQLite database
- ✅ Launches frontend

**Wait for these messages:**
```
pulseai-ollama   | [GIN] 2025/... | 200 | GET "/api/tags"
pulseai-backend  | serving on port 5000
```

### Step 3: Open and Use
1. **Open browser:** http://localhost:5000
2. **Login:** Username `askan`, Password `askan`
3. **Start chatting!**

## Usage

### Upload Excel Files
1. Click **"+"** button → **"Upload Document"**
2. Select your Excel files (can upload multiple)
3. Wait for "Processing complete"
4. Ask questions about your data!

### Ask Questions
**General questions** (uses Ollama AI):
```
"What is Python?"
"Explain machine learning"
"How does RAG work?"
```

**Data questions** (uses your Excel data):
```
"What is total revenue?"
"Show me sales by month"
"Compare Q1 vs Q2"
"Top 10 customers"
```

### See Reasoning Steps
Every answer shows:
- 🔍 "Analyzing query..."
- 📊 "Executing SQL Query: SELECT..."
- ✅ "Returned X rows"
- Final answer with exact numbers

## Features

✅ **Transparent backgrounds** - No grey/silver boxes  
✅ **Streaming responses** - See AI thinking in real-time  
✅ **Reasoning steps** - Full transparency  
✅ **FAISS vector search** - Smart document retrieval  
✅ **Hybrid RAG** - Vector + keyword search  
✅ **Zero hallucination** - Database-only answers  
✅ **Multi-file Excel** - Process 10k+ files  
✅ **SQLite WAL mode** - Fast concurrent access  

## Troubleshooting

### Ollama not responding?
```bash
# Check if Ollama is running
docker ps | grep ollama

# View Ollama logs
docker logs pulseai-ollama

# Pull model manually
docker exec -it pulseai-ollama ollama pull llama3.2
```

### Port already in use?
```bash
# Stop existing containers
docker-compose down

# Start fresh
docker-compose up --build
```

### Python import errors?
```bash
# Rebuild with fresh image
docker-compose down
docker-compose build --no-cache
docker-compose up
```

## Advanced Usage

### Use Cloud AI (Optional)
Add to `.env` file:
```env
OPENAI_API_KEY=your-key-here
GEMINI_API_KEY=your-key-here
```

Then select "GPT-4.1" or "Gemini 2.5" from model dropdown.

### View Logs
```bash
# Backend logs
docker logs -f pulseai-backend

# Ollama logs
docker logs -f pulseai-ollama
```

### Stop Everything
```bash
# Stop containers (keeps data)
docker-compose down

# Stop and delete everything
docker-compose down -v
```

## File Upload Support

- ✅ **Excel** (.xlsx, .xls) - All sheets processed
- ✅ **PDF** (.pdf) - Text extraction
- ✅ **Word** (.docx) - Full text
- ✅ **ZIP** (.zip) - Extracts and processes all files
- ✅ **HTML** (.html) - Clean text extraction
- ✅ **TXT** (.txt) - Direct processing

## Key Differences from Replit

| Feature | Replit | Docker Local |
|---------|--------|--------------|
| Database | PostgreSQL (Neon) | SQLite with WAL |
| Storage | Cloud-based | Local files |
| Ollama | Not available | Fully working |
| RAG/FAISS | Limited | Full support |
| Data persistence | Always | Always |
| Setup | Zero config | 1 command |

## Need Help?

1. **Check logs:** `docker logs -f pulseai-backend`
2. **Read documentation:** `README.md`, `DOCKER_SETUP_GUIDE.md`
3. **Test connection:** Visit http://localhost:5000

---

**That's it!** Three steps and you're running a production-grade CEO analytics chatbot locally.

**No API keys required** for basic usage (uses Ollama).  
**Complete privacy** - everything runs on your machine.  
**Zero hallucination** - all numbers from your actual data.
