# 🚀 Quick Start Guide - Run CEO Chatbot Locally (No Database)

This guide helps you run CEO Chatbot on your local machine **without PostgreSQL**. Perfect for testing and development!

---

## ✅ Prerequisites

You need these installed on your Mac:

1. **Node.js** (v18 or higher)
   - Check: `node --version`
   - Install: https://nodejs.org

2. **Python 3** (3.8 or higher)
   - Check: `python3 --version`
   - Should already be on macOS

3. **Ollama** (for local AI)
   - Check: `ollama --version`
   - Install: https://ollama.ai

---

## 📦 Step 1: Install Dependencies

Open Terminal in your project folder (`ChatReplicate` or whatever you named it):

```bash
# Install Node.js packages
npm install

# Create Python virtual environment
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# Install Python dependencies
pip install numpy faiss-cpu requests beautifulsoup4 lxml pdfplumber python-docx openpyxl
```

---

## 🔧 Step 2: Create .env File

Create a file called `.env` in the project root with this content:

```bash
# Session Secret (required)
SESSION_SECRET=your-secret-key-change-this-abc123xyz789

# Database (leave empty to use in-memory storage)
# DATABASE_URL=

# Port (optional)
PORT=5000
```

**Note:** Since `DATABASE_URL` is commented out (or empty), the app will use **in-memory storage**. Your data will reset when you restart the server!

---

## 🤖 Step 3: Start Ollama

In a **new terminal window**:

```bash
# Start Ollama server
ollama serve
```

**Keep this terminal running!** You should see:
```
Ollama is running
```

If you get "address already in use" error, Ollama is already running - that's fine! ✅

---

## 📥 Step 4: Download AI Model

In **another terminal window**:

```bash
# Download Llama 3.2 model (2GB - might take a few minutes)
ollama pull llama3.2

# Optional: Download faster model for testing
ollama pull phi3
```

---

## 🚀 Step 5: Start CEO Chatbot

Back in your **main terminal** (with virtual environment activated):

```bash
# Make sure virtual environment is active
source .venv/bin/activate

# Start the application
npm run dev
```

You should see:
```
⚠️  Running without database - using in-memory storage only
   Data will be lost when server restarts!
9:00:00 AM [express] serving on port 5000
```

---

## 🌐 Step 6: Open in Browser

Open your browser and go to:

```
http://localhost:5000
```

**Login with:**
- Username: `askan`
- Password: `askan`

---

## ✅ Success!

You should now see the CEO Chatbot chat interface. Start chatting! 🎉

---

## 🛠️ Troubleshooting

### Error: "DATABASE_URL must be set"

**Fix:** Make sure your `.env` file has `SESSION_SECRET` and that `DATABASE_URL` is either:
- Commented out with `#`
- Empty: `DATABASE_URL=`
- Not present at all

### Error: "Cannot connect to Ollama"

**Fix:**
1. Make sure Ollama is running: `ollama serve`
2. Test connection: `curl http://localhost:11434/api/tags`
3. If nothing works, restart Ollama

### Error: "Module not found" or Python errors

**Fix:**
1. Activate virtual environment: `source .venv/bin/activate`
2. Reinstall Python deps: `pip install numpy faiss-cpu requests beautifulsoup4 lxml pdfplumber python-docx openpyxl`

### Port 5000 already in use

**Fix:** Change the port in `.env`:
```
PORT=3000
```

Then access at `http://localhost:3000`

---

## 🔄 Daily Workflow

Every time you want to run CEO Chatbot:

```bash
# Terminal 1: Start Ollama (if not running)
ollama serve

# Terminal 2: Start CEO Chatbot
cd /path/to/ChatReplicate
source .venv/bin/activate
npm run dev
```

---

## 💾 Want to Save Data?

If you want your conversations and documents to persist:

1. Install PostgreSQL: https://postgresapp.com/ (easiest for Mac)

2. Create database:
```bash
createdb purecsgpt
```

3. Update `.env`:
```bash
DATABASE_URL=postgresql://yourusername@localhost:5432/purecsgpt
```

4. Run migrations:
```bash
npm run db:push
```

5. Restart app:
```bash
npm run dev
```

Now you'll see:
```
✅ PostgreSQL database connected
```

---

## 📚 Next Steps

- Check out `LOCAL_SETUP_GUIDE.md` for advanced configuration
- Read `README.md` for full feature documentation
- Explore the ChatGPT-style interface with dark/light themes!

---

## ❓ Still Having Issues?

1. Make sure all prerequisites are installed
2. Check that Ollama is running
3. Verify virtual environment is activated
4. Look at terminal output for specific error messages

**Common issues:**
- Forgot to activate virtual environment → `source .venv/bin/activate`
- Ollama not running → `ollama serve` in separate terminal
- Missing Python packages → `pip install` command above
- .env file missing → Create it with SESSION_SECRET

---

**Enjoy chatting with your local AI!** 🤖✨
