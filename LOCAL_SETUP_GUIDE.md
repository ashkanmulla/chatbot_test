# 🚀 CEO Chatbot - Local Setup Guide

Complete step-by-step instructions to run CEO Chatbot on your laptop.

---

## 📋 Prerequisites

Before starting, ensure you have:

1. **Node.js** (v18 or higher)
   - Download: https://nodejs.org/
   - Verify: `node --version`

2. **Python 3.8+**
   - Download: https://www.python.org/downloads/
   - Verify: `python3 --version`

3. **Git**
   - Download: https://git-scm.com/
   - Verify: `git --version`

4. **PostgreSQL** (optional - only if you want database persistence)
   - Download: https://www.postgresql.org/download/
   - Or use Replit's built-in database

---

## 📥 Step 1: Clone the Repository

```bash
# Clone the project
git clone <your-repository-url>
cd purecsgpt

# Or if you have the project already downloaded, navigate to it
cd path/to/purecsgpt
```

---

## 📦 Step 2: Install Node.js Dependencies

```bash
# Install all npm packages
npm install
```

This will install all required packages including:
- Express (backend server)
- React + Vite (frontend)
- Drizzle ORM (database)
- All UI components

---

## 🐍 Step 3: Install Python Dependencies

```bash
# Install required Python packages
pip install requests numpy faiss-cpu beautifulsoup4 lxml rank-bm25 scikit-learn pdfplumber python-docx openpyxl pypdf2
```

**Required Python packages:**
- `requests` - HTTP requests
- `numpy` - Numerical computations
- `faiss-cpu` - Vector similarity search
- `beautifulsoup4` + `lxml` - HTML parsing
- `rank-bm25` - Keyword search
- `scikit-learn` - Machine learning utilities
- `pdfplumber` - PDF processing
- `python-docx` - DOCX processing
- `openpyxl` - Excel processing
- `pypdf2` - PDF reading

**Optional (for web search):**
```bash
pip install duckduckgo-search
```

---

## 🤖 Step 4: Install and Setup Ollama

Ollama runs the AI models locally on your laptop.

### Install Ollama

**For macOS:**
```bash
# Download and install from
https://ollama.ai

# Or using Homebrew
brew install ollama
```

**For Windows:**
```bash
# Download installer from
https://ollama.ai
```

**For Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

### Pull AI Models

After installing Ollama, download the AI models:

```bash
# Start Ollama service
ollama serve

# In a new terminal, pull models
ollama pull llama3.2      # Fast, good quality (recommended)
ollama pull mistral       # Alternative model
ollama pull phi3          # Smallest/fastest for testing
```

**Model Selection:**
- **llama3.2** (4.9GB) - Best balance of speed and quality
- **phi3** (2.3GB) - Fastest, good for testing
- **mistral** (4.1GB) - Alternative option

### Verify Ollama is Running

```bash
# Test if Ollama is accessible
curl http://localhost:11434/api/tags
```

You should see a JSON response with available models.

---

## 🗄️ Step 5: Setup Database (Optional)

### Option A: Use In-Memory Storage (Simplest)

No setup needed! The app will use in-memory storage by default.

**Note:** Data will be lost when server restarts.

### Option B: Use PostgreSQL (Persistent Storage)

1. **Install PostgreSQL** (if not already installed)

2. **Create Database:**
```bash
# Login to PostgreSQL
psql postgres

# Create database
CREATE DATABASE purecsgpt;

# Create user (optional)
CREATE USER purecsgpt_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE purecsgpt TO purecsgpt_user;

# Exit psql
\q
```

3. **Set Environment Variable:**
```bash
# Create .env file in project root
echo "DATABASE_URL=postgresql://purecsgpt_user:your_password@localhost:5432/purecsgpt" > .env
```

4. **Run Database Migrations:**
```bash
npm run db:push
```

---

## ⚙️ Step 6: Configure Environment

Create a `.env` file in the project root:

```bash
# Database (optional)
DATABASE_URL=postgresql://username:password@localhost:5432/purecsgpt

# Session Secret
SESSION_SECRET=your-secret-key-here-change-in-production

# Port (optional - defaults to 5000)
PORT=5000
```

**Generate a session secret:**
```bash
# On macOS/Linux
openssl rand -base64 32

# Or use any random string
```

---

## 🚀 Step 7: Start the Application

### Start Ollama (in Terminal 1)
```bash
ollama serve
```

**Important:** Keep this terminal running!

### Start CEO Chatbot (in Terminal 2)
```bash
npm run dev
```

This command will:
1. Start the Express backend server (port 5000)
2. Start the Vite development server (frontend)
3. Open your browser automatically

---

## 🌐 Step 8: Access the Application

Open your browser and navigate to:

```
http://localhost:5000
```

**Default Login:**
- Username: `askan`
- Password: `askan`

---

## ✅ Verify Everything Works

### Test 1: Basic Chat
1. Login to the application
2. Type a message: "Hello, how are you?"
3. You should see a streaming response from the AI

### Test 2: Document Upload
1. Click the "+" button in the chat input
2. Select "Upload Document"
3. Upload a .txt or .pdf file
4. Ask a question about the document
5. The AI should answer using the document content

### Test 3: Web Search
1. Click the "+" button
2. Select "Web Search"
3. Type: "What's the weather today?"
4. You should see web search results (if duckduckgo-search is installed)

---

## 🔧 Troubleshooting

### Issue: "Cannot connect to Ollama"
**Solution:**
```bash
# Make sure Ollama is running
ollama serve

# Test connection
curl http://localhost:11434/api/tags
```

### Issue: "Python module not found"
**Solution:**
```bash
# Install missing Python packages
pip install requests numpy faiss-cpu beautifulsoup4 lxml rank-bm25 scikit-learn
```

### Issue: "Database connection failed"
**Solution:**
- Check if PostgreSQL is running
- Verify DATABASE_URL in .env is correct
- Or remove DATABASE_URL to use in-memory storage

### Issue: "Port 5000 already in use"
**Solution:**
```bash
# Change port in .env
echo "PORT=3000" >> .env

# Or kill process using port 5000
# On macOS/Linux:
lsof -ti:5000 | xargs kill -9

# On Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### Issue: "npm install fails"
**Solution:**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
rm -rf node_modules package-lock.json

# Reinstall
npm install
```

### Issue: "Slow AI responses"
**Solution:**
- Use a smaller model: `ollama pull phi3`
- Close other applications to free up RAM
- Ensure you have at least 8GB RAM available
- Consider using GPU acceleration if available

---

## 🎯 Performance Optimization

### For Faster Responses:
1. **Use Smaller Models:**
   ```bash
   ollama pull phi3  # Fastest
   ```

2. **Increase RAM Allocation:**
   - Close unnecessary applications
   - Recommended: 8GB+ RAM

3. **Enable GPU (if available):**
   - Ollama automatically uses GPU if detected
   - Verify: Check Ollama logs for "GPU detected"

4. **Adjust Context Window:**
   - Edit `server/ai/chat_handler.py`
   - Reduce `num_ctx` parameter (default: 4096)

---

## 📊 Features Available Locally

✅ **Working Features:**
- AI chat with multiple models
- Document upload (PDF, DOCX, XLSX, TXT, etc.)
- RAG (Retrieval-Augmented Generation)
- Web search integration
- Conversation history
- Multi-user support (with database)
- Thinking indicators
- Streaming responses

❌ **Not Available Locally:**
- Cloud deployment
- Custom domains
- Production-scale performance

---

## 🔄 Updating the Application

```bash
# Pull latest changes
git pull origin main

# Update Node.js dependencies
npm install

# Update Python dependencies
pip install --upgrade requests numpy faiss-cpu

# Update database schema (if using PostgreSQL)
npm run db:push
```

---

## 📝 Development Workflow

### Making Changes

1. **Frontend Changes:**
   - Edit files in `client/src/`
   - Changes auto-reload in browser

2. **Backend Changes:**
   - Edit files in `server/`
   - Server auto-restarts

3. **Python AI Changes:**
   - Edit files in `server/ai/`
   - Restart the app: `Ctrl+C` then `npm run dev`

### Testing

```bash
# Run in development mode
npm run dev

# Build for production
npm run build

# Run production build
npm start
```

---

## 🛡️ Security Notes

**For Production Deployment:**

1. **Change Default Credentials:**
   - Update default username/password in database

2. **Use Strong Session Secret:**
   - Generate: `openssl rand -base64 32`
   - Add to `.env`: `SESSION_SECRET=your-secret`

3. **Enable HTTPS:**
   - Use reverse proxy (nginx, Apache)
   - Configure SSL certificates

4. **Set Environment:**
   ```bash
   NODE_ENV=production
   ```

5. **Database Security:**
   - Use strong database passwords
   - Limit database access to localhost

---

## 📞 Support

**Common Commands:**

```bash
# Check if everything is installed
node --version && python3 --version && ollama --version

# View logs
npm run dev  # Shows all logs

# Stop all processes
Ctrl+C in terminals

# Reset database (WARNING: deletes all data)
npm run db:push --force
```

**Need Help?**
- Check logs in terminal for error messages
- Verify Ollama is running: `curl http://localhost:11434/api/tags`
- Ensure all dependencies are installed
- Check port 5000 is not in use

---

## 🎉 You're Ready!

Your CEO Chatbot installation is complete! You now have:

✅ AI-powered chat running locally
✅ Document upload and RAG working
✅ Web search enabled
✅ Thinking indicators showing
✅ Multi-conversation support

**Next Steps:**
1. Upload some documents
2. Try different AI models
3. Enable web search for current information
4. Customize the UI if needed

**Enjoy your private AI assistant!** 🚀
