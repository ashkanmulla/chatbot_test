# 📥 How to Download and Run UAEGPT on Your Local Laptop

Complete step-by-step guide to download this project from Replit and run it on your local computer.

---

## 🎯 Quick Overview

You'll learn how to:
1. Download the project from Replit
2. Install required software (Node.js, Python, Ollama)
3. Set up the environment
4. Run UAEGPT locally

**Time Required:** 15-30 minutes

---

## 📥 Part 1: Download Project from Replit

### Method 1: Download as ZIP (Recommended)

1. **In your Replit project**, click the **three dots (⋮)** in the top-left corner
2. Select **"Download as ZIP"**
3. Save the file to your laptop (e.g., `Downloads` folder)
4. **Extract the ZIP file:**
   - **Windows:** Right-click → "Extract All"
   - **Mac:** Double-click the ZIP file
   - **Linux:** `unzip uaegpt.zip`

### Method 2: Clone with Git (Alternative)

If you prefer using Git:

```bash
# Clone the repository
git clone https://your-replit-git-url.git
cd your-project-name
```

**To get the Git URL:**
- Go to your Replit project
- Click the Version Control tab
- Copy the Git remote URL

---

## 💻 Part 2: Install Required Software

### 1. Install Node.js

**What is it?** JavaScript runtime needed for the application.

**Download and Install:**

- **Windows/Mac:** https://nodejs.org/ (Download LTS version)
- **Linux:** 
  ```bash
  # Ubuntu/Debian
  curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -
  sudo apt-get install -y nodejs
  
  # Or use nvm (recommended)
  curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
  nvm install --lts
  ```

**Verify Installation:**
```bash
node --version   # Should show v18.x.x or higher
npm --version    # Should show 9.x.x or higher
```

### 2. Install Python 3

**What is it?** Programming language needed for AI processing.

**Download and Install:**

- **Windows:** https://www.python.org/downloads/ (Check "Add Python to PATH")
- **Mac:** 
  ```bash
  # Using Homebrew (recommended)
  brew install python@3.11
  ```
- **Linux:**
  ```bash
  sudo apt-get update
  sudo apt-get install python3 python3-pip
  ```

**Verify Installation:**
```bash
python3 --version   # Should show 3.8 or higher
pip3 --version      # Should show pip installer
```

### 3. Install Ollama (AI Engine)

**What is it?** Runs AI models locally on your computer.

**Download and Install:**

- **Mac:** 
  ```bash
  # Option 1: Download from website
  # Visit: https://ollama.ai
  
  # Option 2: Using Homebrew
  brew install ollama
  ```

- **Windows:**
  ```bash
  # Download installer from: https://ollama.ai
  # Run the .exe installer
  ```

- **Linux:**
  ```bash
  curl -fsSL https://ollama.ai/install.sh | sh
  ```

**Verify Installation:**
```bash
ollama --version   # Should show version number
```

### 4. Install PostgreSQL (Optional)

**What is it?** Database for storing conversations and documents.

**Note:** PostgreSQL is optional. The app can run with in-memory storage.

- **Download:** https://www.postgresql.org/download/
- **Mac:** `brew install postgresql@15`
- **Linux:** `sudo apt-get install postgresql postgresql-contrib`

---

## ⚙️ Part 3: Set Up the Project

### Step 1: Navigate to Project Folder

```bash
# Open terminal/command prompt
# Navigate to where you extracted the project

cd path/to/uaegpt
# Example: cd ~/Downloads/uaegpt
```

### Step 2: Install Node.js Dependencies

```bash
npm install
```

This will install all required packages (~2-3 minutes).

**If you see errors:**
```bash
# Clear cache and try again
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

### Step 3: Install Python Dependencies

```bash
# Install all required Python packages
pip3 install requests numpy faiss-cpu beautifulsoup4 lxml rank-bm25 scikit-learn pdfplumber python-docx openpyxl pypdf2
```

**Optional (for web search):**
```bash
pip3 install duckduckgo-search
```

**If pip3 doesn't work, try:**
```bash
python3 -m pip install requests numpy faiss-cpu beautifulsoup4 lxml rank-bm25 scikit-learn pdfplumber python-docx openpyxl pypdf2
```

### Step 4: Pull AI Models

```bash
# Start Ollama service first
ollama serve

# In a NEW terminal window, pull models:
ollama pull llama3.2     # Recommended (4.9GB)
ollama pull phi3         # Smaller/faster (2.3GB)
ollama pull mistral      # Alternative (4.1GB)
```

**Choose one model to start.** You can download more later.

### Step 5: Configure Environment (Optional)

Create a `.env` file in the project root:

```bash
# Create .env file
touch .env

# Edit with your preferred editor
nano .env
# Or: code .env (VS Code)
# Or: notepad .env (Windows)
```

**Add these settings:**
```env
# Session Secret (generate a random string)
SESSION_SECRET=your-random-secret-key-here

# Database (optional - comment out to use in-memory storage)
# DATABASE_URL=postgresql://username:password@localhost:5432/uaegpt

# Port (optional - defaults to 5000)
PORT=5000
```

**To generate a session secret:**
```bash
# Mac/Linux:
openssl rand -base64 32

# Windows (use any random string):
# Example: mySecretKey123!@#Random
```

---

## 🚀 Part 4: Run the Application

### Step 1: Start Ollama

**Open Terminal 1:**
```bash
ollama serve
```

**Keep this terminal running!** You should see:
```
Ollama is running on http://localhost:11434
```

### Step 2: Start the Application

**Open Terminal 2:**
```bash
npm run dev
```

You should see:
```
[express] serving on port 5000
```

### Step 3: Open in Browser

1. Open your web browser
2. Go to: **http://localhost:5000**
3. You should see the UAEGPT login page!

**Default Login:**
- Username: `askan`
- Password: `askan`

---

## ✅ Verify Everything Works

### Test 1: Basic Chat
1. Login to the application
2. Type: "Hello, how are you?"
3. You should see a streaming response ✅

### Test 2: Chart Generation
1. Type: "Create a bar chart showing sales: Jan 100, Feb 150, Mar 200"
2. You should see an interactive bar chart! ✅

### Test 3: Document Upload
1. Click the "+" button
2. Select "Upload Document"
3. Upload a .txt or .pdf file
4. Ask: "What is this document about?"
5. AI responds using your document ✅

### Test 4: Web Search (Optional)
1. Click the "+" button
2. Select "Web Search" (green checkmark appears)
3. Type: "What's the weather today?"
4. You should see web search results ✅

---

## 🎨 Features You Can Use

### 📊 Chart Generation

UAEGPT can automatically create visualizations! Try these examples:

**Bar Chart:**
```
"Show me a bar chart comparing: Apples 50, Oranges 30, Bananas 70"
```

**Line Chart:**
```
"Create a line chart showing temperature trend: Mon 20°C, Tue 22°C, Wed 25°C, Thu 23°C, Fri 21°C"
```

**Pie Chart:**
```
"Make a pie chart of market share: Company A 40%, Company B 30%, Company C 20%, Company D 10%"
```

The AI will automatically detect numerical data and create appropriate visualizations!

### 📄 Document Analysis

Upload any of these formats:
- PDF documents
- Word documents (.docx)
- Excel spreadsheets (.xlsx)
- HTML files
- Text files (.txt)
- Markdown (.md)
- ZIP archives (extracts automatically)

Then ask questions about the content!

### 🔍 Web Search

Enable web search for current information:
- Latest news
- Current prices
- Weather
- Recent events

---

## 🔧 Troubleshooting

### Issue 1: "Cannot connect to Ollama"

**Solution:**
```bash
# Make sure Ollama is running
ollama serve

# Test connection
curl http://localhost:11434/api/tags
```

If it doesn't work:
- Restart Ollama
- Check firewall settings
- Try: `ollama run llama3.2` to test directly

### Issue 2: "Port 5000 already in use"

**Solution:**
```bash
# Option 1: Change port in .env
echo "PORT=3000" >> .env

# Option 2: Kill process on port 5000
# Mac/Linux:
lsof -ti:5000 | xargs kill -9

# Windows:
netstat -ano | findstr :5000
taskkill /PID <PID_NUMBER> /F
```

### Issue 3: "Python module not found"

**Solution:**
```bash
# Reinstall Python packages
pip3 install --upgrade requests numpy faiss-cpu beautifulsoup4 lxml rank-bm25 scikit-learn pdfplumber python-docx openpyxl

# Or use specific Python version
python3.11 -m pip install requests numpy faiss-cpu
```

### Issue 4: "npm install fails"

**Solution:**
```bash
# Clear everything and start fresh
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

### Issue 5: "Charts not displaying"

**Solution:**
- Refresh the page (Ctrl/Cmd + R)
- Make sure you're asking for numerical data
- Try this exact phrase: "Create a bar chart showing: A 10, B 20, C 30"

### Issue 6: "Slow AI responses"

**Solutions:**
```bash
# Use smaller model
ollama pull phi3
ollama run phi3

# Or reduce context window (advanced)
# Edit server/ai/chat_handler.py
# Find num_ctx and reduce from 4096 to 2048
```

---

## 📊 System Requirements

### Minimum Requirements:
- **RAM:** 8GB (16GB recommended)
- **Storage:** 10GB free space
- **Processor:** Modern CPU (Intel i5 or equivalent)
- **Internet:** For initial download and model pull

### Recommended for Best Performance:
- **RAM:** 16GB+
- **Storage:** 20GB+ free space
- **Processor:** Intel i7/M1/M2 or equivalent
- **GPU:** Optional but faster (Ollama auto-detects)

---

## 🔄 Updating the Application

If you make changes or pull updates from Replit:

```bash
# Update Node dependencies
npm install

# Update Python dependencies
pip3 install --upgrade requests numpy faiss-cpu

# Restart the application
# Stop it (Ctrl+C in both terminals)
# Then restart:
# Terminal 1: ollama serve
# Terminal 2: npm run dev
```

---

## 🛑 Stopping the Application

```bash
# In both terminal windows, press:
Ctrl + C

# This stops:
# - Terminal 1: Ollama service
# - Terminal 2: UAEGPT application
```

---

## 💡 Tips and Best Practices

### 1. Keep Ollama Running
Always start `ollama serve` before running the app.

### 2. Model Selection
- **Fast responses:** Use `phi3`
- **Better quality:** Use `llama3.2`
- **Best balance:** Use `llama3.2` (default)

### 3. Chart Generation
Be specific with your data:
- Good: "Bar chart: Jan 100, Feb 150, Mar 200"
- Bad: "Make a chart"

### 4. Document Upload
- PDFs work best under 10MB
- For large files, split into smaller parts
- Text-heavy documents work better than image-heavy ones

### 5. Web Search
- Enable only when you need current information
- Disable for general knowledge questions (faster)

---

## 📞 Getting Help

### Check Logs

**Terminal logs** show errors:
- Backend: Terminal 2 (where you ran `npm run dev`)
- Ollama: Terminal 1 (where you ran `ollama serve`)

**Browser console** (F12 or Cmd+Option+I):
- Shows frontend errors
- Look for red errors

### Common Commands

```bash
# Check if everything is installed
node --version && python3 --version && ollama --version

# Test Ollama
curl http://localhost:11434/api/tags

# View Ollama models
ollama list

# Remove a model (if needed)
ollama rm model-name

# Check disk space
df -h  # Mac/Linux
wmic logicaldisk get size,freespace,caption  # Windows
```

---

## 🎉 You're Ready!

Your UAEGPT installation is complete! You now have:

✅ Full-stack AI chat application
✅ Document upload and RAG working
✅ Interactive chart generation
✅ Web search capabilities
✅ Multi-conversation support
✅ 100% local and private

**Enjoy your AI assistant!** 🚀

---

## 🆘 Still Having Issues?

1. **Read error messages carefully** - They usually tell you what's wrong
2. **Check all terminals are running** - Both Ollama and the app
3. **Verify installations** - Run all the `--version` commands
4. **Restart everything** - Sometimes a fresh start fixes issues
5. **Check system resources** - Make sure you have enough RAM free

---

## 📚 Additional Resources

- **Ollama Documentation:** https://ollama.ai/docs
- **Node.js Guide:** https://nodejs.org/en/docs/
- **Python Tutorial:** https://docs.python.org/3/tutorial/

---

**Last Updated:** November 2025  
**Version:** 1.0.0  
**Maintainer:** Askan Mulla
