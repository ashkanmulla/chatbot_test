# ✅ PulseAI Chatbot - SQLite Quick Start (No Database Hassles!)

## 🎉 What's New: SQLite Instead of PostgreSQL!

**Your request has been completed!** PulseAI Chatbot now uses **SQLite** - a simple, local file-based database with ZERO configuration needed!

### ✅ Problems Solved:
- ❌ **NO MORE** PostgreSQL port 5432 conflicts!
- ❌ **NO MORE** database server configuration!
- ❌ **NO MORE** connection string errors!
- ✅ **JUST WORKS** out of the box!

### ✅ How It Works:
- **Database file**: `database/pulseai.db` (automatically created)
- **Excel data**: Saved directly to local SQLite database
- **No configuration**: Just start the app and go!

---

## 🚀 Running Locally (Your Laptop)

### Method 1: Without Docker (Simplest)

```bash
# 1. Install dependencies
npm install

# 2. Start Ollama (in separate terminal)
ollama serve

# 3. Pull models
ollama pull llama3.2
ollama pull llama3.1
ollama pull deepseek-r1

# 4. Start application
npm run dev
```

**Expected output:**
```
✅ SQLite database connected at: /path/to/database/pulseai.db
📊 Excel data will be saved to local SQLite database
✅ SQLite database initialized successfully
[express] serving on port 5000
```

**Access**: http://localhost:5000  
**Login**: `askan` / `askan`

---

### Method 2: With Docker (Recommended)

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Start Docker containers
docker-compose up --build
```

**Wait for:**
- Ollama to pull models (~10-20 minutes first time)
- Backend to initialize SQLite database

**Access**: http://localhost:5000  
**Login**: `askan` / `askan`

---

## 📊 What Changed in the Codebase

### Files Modified:
1. **`shared/schema.ts`**: Converted from `pgTable` to `sqliteTable`
   - Changed `varchar` → `text`
   - Changed `timestamp` → `integer` with timestamp mode
   - Changed `jsonb` → `text` with JSON mode

2. **`server/db.ts`**: SQLite connection instead of PostgreSQL
   - Uses `better-sqlite3` package
   - Creates `database/pulseai.db` automatically
   - No connection string needed!

3. **`server/init-db.ts`**: New database initialization
   - Creates all tables on startup
   - Auto-creates demo user (askan/askan)
   - No migrations needed!

4. **`docker-compose.yml`**: Removed PostgreSQL service
   - Only Ollama + Backend containers
   - SQLite volume for persistence

5. **`.env.example`**: Removed PostgreSQL variables
   - No `DATABASE_URL` needed!
   - Only `SESSION_SECRET` required

---

## 🧪 Test Your Setup

### Test 1: Check Database File

```bash
ls -lh database/

# Should see:
# pulseai.db (>50KB if tables created)
```

---

### Test 2: Query Database Directly

```bash
# Access SQLite CLI
sqlite3 database/pulseai.db

# Run query
SELECT * FROM users;

# Exit
.exit
```

---

### Test 3: Upload Excel and Ask Questions

1. Open http://localhost:5000
2. Login: `askan` / `askan`
3. Click "+" → "Upload Document"
4. Upload an Excel file
5. Ask: **"Show me data from the file"**
6. ✅ Verify: SQL queries appear in thinking indicators
7. ✅ Verify: Only database data is shown (no hallucinations!)

---

## 🔒 Data Persistence

### Where is my data?
- **SQLite file**: `database/pulseai.db`
- **Uploaded files**: Processed into database chunks
- **Chat history**: Saved in database
- **Excel data**: Stored in `documents` and `document_chunks` tables

### How to backup?
```bash
# Backup database
cp database/pulseai.db backup-$(date +%Y%m%d).db

# Or use SQLite backup command
sqlite3 database/pulseai.db ".backup backup.db"
```

### How to reset?
```bash
# Delete database (will be recreated on restart)
rm database/pulseai.db

# Restart application
npm run dev
```

---

## 📦 Database Schema

```sql
-- Users (authentication)
CREATE TABLE users (
  id TEXT PRIMARY KEY,
  username TEXT NOT NULL UNIQUE,
  password TEXT NOT NULL,
  email TEXT,
  role TEXT NOT NULL DEFAULT 'user',
  created_at INTEGER NOT NULL
);

-- Conversations (chat sessions)
CREATE TABLE conversations (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id),
  title TEXT,
  model TEXT NOT NULL DEFAULT 'llama3.2',
  created_at INTEGER NOT NULL,
  updated_at INTEGER NOT NULL
);

-- Messages (chat history)
CREATE TABLE messages (
  id TEXT PRIMARY KEY,
  conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
  role TEXT NOT NULL,
  content TEXT NOT NULL,
  metadata TEXT,
  timestamp INTEGER NOT NULL
);

-- Documents (uploaded Excel/PDF files)
CREATE TABLE documents (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id),
  filename TEXT NOT NULL,
  file_type TEXT NOT NULL,
  file_size INTEGER NOT NULL,
  content_hash TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'processing',
  chunk_count INTEGER DEFAULT 0,
  created_at INTEGER NOT NULL
);

-- Document Chunks (RAG vector search)
CREATE TABLE document_chunks (
  id TEXT PRIMARY KEY,
  document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  chunk_index INTEGER NOT NULL,
  content TEXT NOT NULL,
  metadata TEXT,
  created_at INTEGER NOT NULL
);

-- Sessions (authentication)
CREATE TABLE sessions (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  expires_at INTEGER NOT NULL,
  created_at INTEGER NOT NULL
);

-- Questions Log ("Most Asked Questions" feature)
CREATE TABLE questions_log (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL REFERENCES users(id),
  question_text TEXT NOT NULL,
  source TEXT NOT NULL DEFAULT 'chat_ui',
  created_at INTEGER NOT NULL
);
```

---

## 🆚 SQLite vs PostgreSQL Comparison

| Feature | SQLite ✅ | PostgreSQL ❌ |
|---------|----------|---------------|
| **Setup** | Zero config | Requires server + port |
| **Port conflicts** | None | Port 5432 conflicts |
| **File-based** | Yes (`pulseai.db`) | No (network server) |
| **Backup** | Copy file | pg_dump required |
| **Performance** | Fast for <100k rows | Better for millions |
| **Concurrent writes** | Limited | Excellent |
| **Best for** | Local dev, small teams | Production, high traffic |

**Verdict**: SQLite is perfect for local development and small deployments!

---

## 🚨 CRITICAL: Database-Only Answers

PulseAI still enforces **STRICT database-only responses**:

✅ **All numbers come from SQL queries**  
✅ **Full SQL traceability in thinking indicators**  
✅ **Zero hallucination - only database facts**  
❌ **Blocks responses if no data exists**

**Test this:**
1. Upload Excel file
2. Ask: "What is the total revenue?"
3. ✅ You should see SQL query in thinking indicator
4. ✅ Response uses ONLY database numbers

---

## 💡 Tips & Tricks

### View SQLite Database in VS Code

Install: **SQLite Viewer** extension

1. Open `database/pulseai.db` in VS Code
2. See all tables and data visually

### Query Database from Terminal

```bash
# Quick query
sqlite3 database/pulseai.db "SELECT COUNT(*) FROM users;"

# Interactive mode
sqlite3 database/pulseai.db
.tables              # List all tables
.schema users        # Show table structure
SELECT * FROM users; # Query data
.exit                # Exit
```

### Optimize Database

```bash
# Vacuum (reclaim space)
sqlite3 database/pulseai.db "VACUUM;"

# Analyze (update statistics)
sqlite3 database/pulseai.db "ANALYZE;"
```

---

## 📚 Next Steps

1. ✅ **Test chat** with local Ollama models
2. ✅ **Upload Excel files** and verify data storage
3. ✅ **Check database** with SQLite CLI
4. ⚠️ **Add API keys** if you want GPT-4.1 or Gemini
5. 🚀 **Deploy** with Docker for production

---

## ❓ Need Help?

- **Database issues**: Check `database/pulseai.db` exists and has size >50KB
- **Startup errors**: Look for initialization logs in terminal
- **Data not persisting**: Verify database file permissions
- **Port conflicts**: Only port 5000 is used now (no 5432!)

**Full guide**: See `DOCKER_SETUP_GUIDE.md`

---

**🎉 Congratulations! PulseAI Chatbot now uses SQLite - simple, fast, and hassle-free!** 🚀
