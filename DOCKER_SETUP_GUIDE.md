# 🚀 PulseAI Chatbot - Complete Docker Setup Guide (SQLite + Local AI)

## 🎯 What Changed: Now Using SQLite!

**✅ NO MORE PostgreSQL port conflicts!**  
**✅ NO MORE database configuration!**  
**✅ Simple local file-based database!**

Your Excel data is saved to: `database/pulseai.db` (automatically created)

---

## 📋 Prerequisites

Before you begin, make sure you have installed:

1. **Docker Desktop** (includes Docker Compose)
   - Windows/Mac: Download from [docker.com](https://www.docker.com/products/docker-desktop/)
   - Linux: Install Docker Engine + Docker Compose

2. **VS Code** (latest version)
   - Download from [code.visualstudio.com](https://code.visualstudio.com/)

3. **VS Code Extensions** (optional but recommended):
   - Docker (by Microsoft)
   - Remote - Containers
   - Python
   - ESLint

4. **System Requirements**:
   - **RAM**: Minimum 8GB, Recommended 16GB+
   - **Storage**: 10GB free space for Docker images and models
   - **CPU**: Multi-core processor (4+ cores recommended)
   - **GPU** (optional): NVIDIA GPU for faster Ollama inference

---

## 🎯 Step-by-Step Setup

### Step 1: Clone/Download the Project

If you downloaded the ZIP from Replit:

```bash
# Extract the ZIP file to your preferred location
# Open terminal in the extracted folder
cd pulseai-chatbot
```

If cloning from GitHub:

```bash
git clone <your-repo-url>
cd pulseai-chatbot
```

---

### Step 2: Open Project in VS Code

```bash
# Open VS Code in the current directory
code .
```

Or:
1. Open VS Code
2. File → Open Folder
3. Select the `pulseai-chatbot` directory

---

### Step 3: Create Environment File

1. **Copy the example file**:
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` file** in VS Code:

   ```env
   # ===== REQUIRED SETTINGS =====
   SESSION_SECRET=your-random-secret-key-12345
   OLLAMA_HOST=http://ollama:11434
   
   # ===== OPTIONAL CLOUD API KEYS =====
   # Leave empty to use only local Ollama models
   OPENAI_API_KEY=  # For GPT-4.1
   GEMINI_API_KEY=  # For Gemini 2.5 Pro
   ```

3. **Notes**:
   - ✅ **SQLite database - No configuration needed!**
   - ✅ Database file automatically created at: `database/pulseai.db`
   - ✅ Local Ollama models work WITHOUT any API keys
   - ⚠️ GPT-4.1 requires `OPENAI_API_KEY` from [platform.openai.com](https://platform.openai.com/api-keys)
   - ⚠️ Gemini requires `GEMINI_API_KEY` from [aistudio.google.com](https://aistudio.google.com/app/apikey)

---

### Step 4: Start Docker Containers

Open VS Code's integrated terminal (`Ctrl+` ` or `Cmd+` `) and run:

```bash
# Build and start all containers
docker-compose up --build
```

**What happens during startup:**

1. **Ollama container** starts and downloads models (10-20 minutes first time):
   - Llama 3.2 3B (~2GB)
   - Llama 3.1 8B (~4.5GB)
   - GPT-OSS 120B (~70GB - if available)
   - DeepSeek R1 8B (~4.5GB)
2. **Backend container** starts Node.js + Python services
3. **SQLite database** automatically created at `database/pulseai.db`

**Expected output:**
```
✅ SQLite database connected at: /path/to/database/pulseai.db
📊 Excel data will be saved to local SQLite database
✅ SQLite database initialized successfully
[express] serving on port 5000
```

---

### Step 5: Pull Ollama Models Manually (if needed)

If models didn't download automatically:

```bash
# In a new terminal window
docker exec -it pulseai-ollama ollama pull llama3.2
docker exec -it pulseai-ollama ollama pull llama3.1
docker exec -it pulseai-ollama ollama pull gpt-oss-120b
docker exec -it pulseai-ollama ollama pull deepseek-r1
```

**Verify models are installed:**
```bash
docker exec -it pulseai-ollama ollama list
```

---

### Step 6: Access PulseAI Chatbot

1. **Open your browser** and go to:
   ```
   http://localhost:5000
   ```

2. **Login with demo credentials**:
   - Username: `askan`
   - Password: `askan`

3. **Start chatting!** 🎉

---

## 🧪 Testing the Setup

### Test 1: Check SQLite Database

In VS Code terminal:

```bash
# Check database file exists
ls -lh database/

# Expected output:
# pulseai.db (size should be >50KB if tables are created)
```

---

### Test 2: Check Ollama Models

```bash
docker exec -it pulseai-ollama ollama list
```

Expected: List of downloaded models (llama3.2, llama3.1, etc.)

---

### Test 3: Test Chat with Local Model

1. Open http://localhost:5000
2. Login with `askan` / `askan`
3. Click "Change model" → Select "Llama 3.2 3B"
4. Ask: **"What is 2 + 2?"**
5. Expected: Working response from local Ollama model

---

### Test 4: Test Excel Upload & SQL Traceability (CRITICAL!)

1. Create a simple Excel file with test data
2. Click "+" button → "Upload Document"
3. Upload the Excel file
4. Ask: **"Show me data from the uploaded file"**
5. **Check for thinking indicators** with SQL queries
6. **Verify**: Response should show database query results
7. **Goal**: Strict database-only answers, zero hallucination!

---

## 📁 Project Structure in Docker

```
docker-compose.yml          # Container orchestration
├── ollama (port 11434)     # Local LLM server
└── backend (port 5000)     # Node.js + Python services
    ├── Express API
    ├── Vite frontend
    ├── Python chat_handler.py
    └── SQLite database (database/pulseai.db)
```

---

## 🐛 Troubleshooting

### Issue 1: "Port 5000 already in use"

**Solution**: Stop the service using port 5000

```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <process-id> /F

# Mac/Linux
lsof -ti:5000 | xargs kill -9
```

Or change port in `docker-compose.yml`:
```yaml
ports:
  - "3000:5000"  # Access at http://localhost:3000
```

---

### Issue 2: "Database not initialized"

**Solution**: Check initialization logs

```bash
# View backend logs
docker-compose logs backend | grep -i "database"

# Should see:
# ✅ SQLite database connected at: ...
# ✅ SQLite database initialized successfully
```

If not, restart:
```bash
docker-compose restart backend
```

---

### Issue 3: Ollama models not downloading

**Solution**: Pull models manually

```bash
# Attach to Ollama container
docker exec -it pulseai-ollama /bin/bash

# Inside container
ollama pull llama3.2
ollama pull llama3.1
exit
```

---

### Issue 4: "GPT-OSS 120B not available"

**Solution**: This model may not exist on Ollama Hub yet. Use alternatives:

```bash
# Use these proven models instead
docker exec -it pulseai-ollama ollama pull llama3.1:70b
docker exec -it pulseai-ollama ollama pull mixtral:8x7b
```

Then update `server/routes.ts` to list the correct model names.

---

### Issue 5: Backend container keeps restarting

**Solution**: Check logs for errors

```bash
# View backend logs
docker-compose logs backend

# Common fixes:
# 1. Delete node_modules and rebuild
docker-compose down
rm -rf node_modules
docker-compose up --build

# 2. Check Python dependencies
docker exec -it pulseai-backend pip3 list
```

---

## 🔥 Quick Commands Reference

### Start/Stop Containers

```bash
# Start in background
docker-compose up -d

# Stop all containers
docker-compose down

# Restart specific service
docker-compose restart backend

# View logs
docker-compose logs -f backend
```

---

### Database Operations (SQLite)

```bash
# Access SQLite database
docker exec -it pulseai-backend sqlite3 database/pulseai.db

# Run SQL query
docker exec -it pulseai-backend sqlite3 database/pulseai.db "SELECT * FROM users;"

# Backup database
docker cp pulseai-backend:/app/database/pulseai.db ./backup.db

# Restore database
docker cp ./backup.db pulseai-backend:/app/database/pulseai.db
docker-compose restart backend
```

---

### Ollama Operations

```bash
# List models
docker exec -it pulseai-ollama ollama list

# Delete a model
docker exec -it pulseai-ollama ollama rm llama3.2

# Check Ollama status
curl http://localhost:11434/api/tags
```

---

## 🚀 Production Deployment Notes

When deploying to production:

1. **Set strong SESSION_SECRET** in `.env`
2. **Backup SQLite database** regularly
3. **Enable HTTPS** with reverse proxy (nginx/Traefik)
4. **Set NODE_ENV=production**
5. **Configure firewall rules**
6. **Monitor container health** with Docker healthchecks

---

## 📊 System Requirements for Different Use Cases

### Development (Your Laptop)
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 20GB for Docker + models
- **CPU**: 4+ cores

### Small Team (5-10 users)
- **RAM**: 16GB
- **Storage**: 50GB SSD
- **CPU**: 8+ cores
- **GPU**: Optional but recommended

### Production (100+ users)
- **RAM**: 32GB+
- **Storage**: 200GB+ NVMe SSD
- **CPU**: 16+ cores
- **GPU**: NVIDIA A100 or similar for Ollama

---

## 🎓 Next Steps

1. **Upload Excel files** using the "+" button → Upload Document
2. **Ask questions** about your data
3. **Verify SQL traceability** in thinking indicators
4. **Test with different models** (Llama, GPT-4.1, Gemini)
5. **Check database-only enforcement** (no hallucinated numbers!)

---

## 🔗 Additional Resources

- **Ollama Documentation**: https://ollama.ai/
- **Docker Compose Guide**: https://docs.docker.com/compose/
- **SQLite Documentation**: https://www.sqlite.org/docs.html
- **VS Code Docker Extension**: https://marketplace.visualstudio.com/items?itemName=ms-azuretools.vscode-docker

---

## ⚠️ CRITICAL: Strict Database-Only Answers

**Your job depends on this!**

PulseAI Chatbot is configured to:
- ✅ **ONLY use numbers from database queries**
- ✅ **Show complete SQL traceability** in thinking indicators
- ✅ **Block responses if no database data exists**
- ❌ **NEVER hallucinate or invent numbers**

**Verification Steps:**
1. Ask: "What is total revenue?"
2. Verify: You see SQL query in thinking indicator
3. Verify: Response only uses database numbers
4. Verify: If no data exists, it says "data unavailable"

---

## 💪 You're All Set!

**PulseAI Chatbot is now running with SQLite in Docker!**

Access it at: **http://localhost:5000**

Login: `askan` / `askan`

**Database**: `database/pulseai.db` (automatically created)

**Need help?** Check the troubleshooting section above or review the logs:
```bash
docker-compose logs -f
```

**Happy chatting!** 🚀
