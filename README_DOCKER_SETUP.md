# CEO Analytics Chatbot - Docker & Local Setup

## 🚀 **Quick Start with Docker** (Recommended)

The easiest way to run the entire stack on your local laptop.

### **Prerequisites**
- Docker Desktop installed
- Git installed
- 8GB RAM minimum (16GB recommended for Ollama models)

### **1-Minute Setup**

```bash
# Clone the repository
git clone <repo-url>
cd ceo-analytics-chatbot

# Start all services
make docker-up
```

That's it! The application will be running at:
- **Frontend**: http://localhost:5000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### **What's Included in Docker?**
- ✅ PostgreSQL database
- ✅ Ollama (local LLM server)
- ✅ FastAPI backend
- ✅ React frontend
- ✅ All dependencies pre-installed

---

## 📋 **Environment Variables**

Create a `.env` file in the root directory:

```env
# OpenAI API Key (for GPT models and Whisper voice transcription)
OPENAI_API_KEY=sk-your-key-here

# Database (automatically configured in docker-compose.yml)
DATABASE_URL=postgresql://ceo_user:ceo_pass_123@localhost:5432/ceo_analytics

# Ollama (automatically configured)
OLLAMA_BASE_URL=http://localhost:11434
```

**Note**: If you only want to use local Ollama models (no GPT, no voice), you can skip the `OPENAI_API_KEY`.

---

## 🛠️ **Make Commands**

We've created a `Makefile` with convenient commands:

| Command | Description |
|---------|-------------|
| `make docker-up` | Start all services with Docker |
| `make docker-down` | Stop all services |
| `make docker-rebuild` | Rebuild images and restart |
| `make docker-logs` | View logs from all containers |
| `make pull-models` | Pull Ollama models |
| `make seed-db` | Seed database with sample data |
| `make clean` | Clean up temporary files |
| `make test` | Run tests |

---

## 🧪 **First Time Setup**

After starting Docker, you need to:

### **1. Pull Ollama Models**

```bash
# Option A: Pull all models (takes 20-30 minutes)
make pull-models

# Option B: Pull just the essentials (faster)
docker exec -it ceo-chatbot-ollama ollama pull llama3.1:8b
docker exec -it ceo-chatbot-ollama ollama pull qwen2:7b
docker exec -it ceo-chatbot-ollama ollama pull sqlcoder
docker exec -it ceo-chatbot-ollama ollama pull mxbai-embed-large
```

### **2. Initialize Database**

```bash
# Run database migrations
docker exec -it ceo-chatbot-backend alembic upgrade head

# Seed with sample data (optional)
docker exec -it ceo-chatbot-backend python -m scripts.seed_database
```

### **3. Upload Excel Files**

```bash
# Run data ingestion
docker exec -it ceo-chatbot-backend python -m scripts.run_ingestion
```

---

## 💻 **Local Development (Without Docker)**

If you prefer to run services locally on your laptop:

### **Backend Setup**

```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment
source .venv/bin/activate  # macOS/Linux
# OR
.venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_URL="postgresql://user:pass@localhost:5432/ceo_analytics"
export OLLAMA_BASE_URL="http://localhost:11434"
export OPENAI_API_KEY="sk-your-key-here"

# Run backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### **Frontend Setup**

```bash
cd client

# Install dependencies
npm install

# Run frontend
npm run dev
```

### **Ollama Setup (Local)**

```bash
# Install Ollama
# macOS: brew install ollama
# Linux: curl -fsSL https://ollama.com/install.sh | sh
# Windows: Download from https://ollama.com

# Start Ollama server
ollama serve

# Pull models
ollama pull llama3.1:8b
ollama pull qwen2:7b
ollama pull sqlcoder
ollama pull mxbai-embed-large
```

### **PostgreSQL Setup (Local)**

```bash
# Install PostgreSQL
# macOS: brew install postgresql
# Ubuntu: sudo apt install postgresql

# Start PostgreSQL
# macOS: brew services start postgresql
# Ubuntu: sudo systemctl start postgresql

# Create database
psql -U postgres
CREATE DATABASE ceo_analytics;
CREATE USER ceo_user WITH PASSWORD 'ceo_pass_123';
GRANT ALL PRIVILEGES ON DATABASE ceo_analytics TO ceo_user;
```

---

## 🎯 **VS Code Setup**

### **1. Install Extensions**

Recommended VS Code extensions:
- Python
- Pylance
- ESLint
- Prettier
- Docker
- PostgreSQL

### **2. Open Workspace**

```bash
# Open project in VS Code
code .
```

### **3. Configure Python Interpreter**

1. Press `Cmd+Shift+P` (macOS) or `Ctrl+Shift+P` (Windows/Linux)
2. Select "Python: Select Interpreter"
3. Choose `./backend/.venv/bin/python`

### **4. Run/Debug Configuration**

Create `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Backend: FastAPI",
      "type": "python",
      "request": "launch",
      "module": "uvicorn",
      "args": [
        "app.main:app",
        "--reload",
        "--host",
        "0.0.0.0",
        "--port",
        "8000"
      ],
      "cwd": "${workspaceFolder}/backend",
      "env": {
        "DATABASE_URL": "postgresql://ceo_user:ceo_pass_123@localhost:5432/ceo_analytics",
        "OLLAMA_BASE_URL": "http://localhost:11434",
        "OPENAI_API_KEY": "sk-your-key-here"
      }
    },
    {
      "name": "Frontend: Vite",
      "type": "node",
      "request": "launch",
      "cwd": "${workspaceFolder}/client",
      "runtimeExecutable": "npm",
      "runtimeArgs": ["run", "dev"],
      "console": "integratedTerminal"
    }
  ]
}
```

### **5. Integrated Terminal**

Open 3 terminals in VS Code:

**Terminal 1: Backend**
```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload
```

**Terminal 2: Frontend**
```bash
cd client
npm run dev
```

**Terminal 3: Ollama**
```bash
ollama serve
```

---

## 🐳 **Docker Architecture**

```
┌─────────────────────────────────────────────────┐
│                                                 │
│  Frontend (React + Vite)                        │
│  Port: 5000                                     │
│                                                 │
└────────────────┬────────────────────────────────┘
                 │
                 │ HTTP Requests
                 ▼
┌─────────────────────────────────────────────────┐
│                                                 │
│  Backend (FastAPI + Python)                     │
│  Port: 8000                                     │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │ Model Router                             │  │
│  │  ├─ GPT-4o (OpenAI)                      │  │
│  │  ├─ GPT-4o-mini (OpenAI)                 │  │
│  │  └─ Local Ollama models                  │  │
│  └──────────────────────────────────────────┘  │
│                                                 │
│  ┌──────────────────────────────────────────┐  │
│  │ Voice Transcription (Whisper)            │  │
│  │  - Multi-language support                │  │
│  │  - Arabic, English, Hindi, etc.          │  │
│  └──────────────────────────────────────────┘  │
│                                                 │
└────┬───────────────────┬───────────────────┬────┘
     │                   │                   │
     │                   │                   │
     ▼                   ▼                   ▼
┌─────────┐      ┌──────────────┐    ┌────────────┐
│         │      │              │    │            │
│ Postgres│      │    Ollama    │    │  OpenAI    │
│  :5432  │      │   :11434     │    │   API      │
│         │      │              │    │            │
└─────────┘      └──────────────┘    └────────────┘
```

---

## 🔧 **Troubleshooting**

### **Ollama models not found**
```bash
# Check if Ollama is running
docker ps | grep ollama

# Pull missing models
docker exec -it ceo-chatbot-ollama ollama pull llama3.1:8b
```

### **Database connection error**
```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Check logs
docker logs ceo-chatbot-db
```

### **Port already in use**
```bash
# Find and kill process using port 8000
lsof -ti:8000 | xargs kill -9

# Or change port in docker-compose.yml
ports:
  - "8001:8000"  # Changed from 8000:8000
```

### **Frontend not connecting to backend**
- Check `VITE_API_URL` in `.env`
- Verify CORS settings in `backend/app/config.py`
- Check browser console for errors

---

## 📝 **Production Deployment Checklist**

Before deploying to production:

- [ ] Set strong `POSTGRES_PASSWORD` in docker-compose.yml
- [ ] Use environment variables for all secrets
- [ ] Enable HTTPS/TLS
- [ ] Set up reverse proxy (nginx)
- [ ] Configure firewall rules
- [ ] Enable Docker restart policies
- [ ] Set up monitoring (Prometheus, Grafana)
- [ ] Configure log aggregation
- [ ] Set up automated backups
- [ ] Test disaster recovery
- [ ] Enable rate limiting
- [ ] Configure auto-scaling (if cloud deployment)

---

## 🎓 **Next Steps**

1. **Upload Data**: Upload your Excel files via the UI
2. **Generate Insights**: Run proactive insight generation
3. **Test Voice**: Click mic button and speak a question
4. **Try Models**: Switch between Llama, Mistral, Qwen, and GPT models
5. **Ask Questions**: Start chatting with the CEO analytics chatbot!

---

## 📚 **Additional Resources**

- [Backend Documentation](./backend/README.md)
- [Accuracy & Safety Contract](./backend/README_ACCURACY_SAFETY.md)
- [API Documentation](http://localhost:8000/docs)
- [Ollama Documentation](https://ollama.com/library)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

**Questions?** Check the troubleshooting section or open an issue on GitHub.
