# Docker Rebuild Guide - Apply Latest Fixes

## ✅ Fixes Ready in Code

All three issues you reported have been fixed in the codebase:

1. **`{"chunk": ""}` removed** - Empty chunks are now filtered while preserving formatting
2. **Attach button hidden during generation** - "+" dropdown disappears while chatbot is responding
3. **GPT-OSS 20B support** - Model name mapping is correct (`gpt-oss-20b` → `gpt-oss:20b`)

## 🔄 Apply Fixes (Rebuild Docker)

Since you're running via Docker on your MacBook, you need to **rebuild the containers** to apply these code changes.

### Step 1: Get Latest Code

If you're using Git:
```bash
cd /path/to/pulseai-chatbot
git pull origin main
```

If you copied files manually:
- Make sure you have the latest `server/routes.ts` and `client/src/components/ChatInputNew.tsx`

### Step 2: Rebuild Docker Containers

```bash
# Stop current containers
docker-compose down

# Rebuild with latest code changes
docker-compose up --build

# OR run in background:
docker-compose up --build -d
```

⏱️ **Expected time:** 2-3 minutes for rebuild

### Step 3: Verify GPT-OSS Installation

The error you saw (`404 Not Found for http://ollama:11434/api/generate`) means GPT-OSS 20B isn't installed in Ollama.

**Check installed models:**
```bash
docker exec -it ollama ollama list
```

**If GPT-OSS 20B is NOT listed, install it:**
```bash
# For 20B variant (16GB RAM required, ~14GB download)
docker exec -it ollama ollama pull gpt-oss:20b

# OR for 120B variant (80GB RAM required, ~65GB download)
docker exec -it ollama ollama pull gpt-oss:120b
```

⏱️ **Download time:** 
- GPT-OSS 20B: ~10-15 minutes (14GB)
- GPT-OSS 120B: ~30-45 minutes (65GB)

**Verify installation:**
```bash
docker exec -it ollama ollama list
# Should show: gpt-oss:20b or gpt-oss:120b
```

## ✅ Test the Fixes

After rebuilding and installing GPT-OSS, test each fix:

### 1. Test Empty Chunk Fix
1. Open chat in browser
2. Send any message: "Hi"
3. **✅ Expected:** Response ends cleanly, NO `{"chunk": ""}` visible

### 2. Test Attach Button Hide
1. Send a message
2. While chatbot is generating response, look at input area
3. **✅ Expected:** "+" button is HIDDEN during generation
4. **✅ Expected:** "+" button REAPPEARS after response completes

### 3. Test GPT-OSS 20B
1. Click model selector dropdown
2. Select "GPT OSS 20B"
3. Send message: "What is AI?"
4. **✅ Expected:** Response streams normally, NO 404/500 errors

### 4. Test Formatting Preserved
1. Send: "Write a Python hello world program"
2. **✅ Expected:** Code block formats correctly with proper spacing

## 🐛 Troubleshooting

### Issue: Still seeing `{"chunk": ""}`
**Cause:** Docker didn't rebuild properly  
**Fix:**
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up
```

### Issue: GPT-OSS 404 Error
**Cause:** Model not installed  
**Fix:**
```bash
docker exec -it ollama ollama pull gpt-oss:20b
```

### Issue: Attach button still showing
**Cause:** Browser cache  
**Fix:** Hard refresh browser (Cmd+Shift+R on Mac)

### Issue: Ollama connection failed
**Cause:** Ollama container not running  
**Fix:**
```bash
docker-compose restart ollama
# Wait 10 seconds for Ollama to start
docker exec -it ollama ollama list
```

## 📊 What Changed in the Code

### Fix 1: Empty Chunk Filter (`server/routes.ts`)
```typescript
// BEFORE: Used .trim() which broke whitespace
if (!line.trim()) continue;

// AFTER: Check length to preserve spaces/newlines
if (line.length === 0) continue;

// BEFORE: No filtering
res.write(`data: ${JSON.stringify({ chunk: content })}\n\n`);

// AFTER: Filter empty strings only
if (content !== undefined && content !== null && content.length > 0) {
  res.write(`data: ${JSON.stringify({ chunk: content })}\n\n`);
}
```

### Fix 2: Hide Attach Button (`client/src/components/ChatInputNew.tsx`)
```typescript
// BEFORE: Always visible
<DropdownMenu>
  <DropdownMenuTrigger>...</DropdownMenuTrigger>
  ...
</DropdownMenu>

// AFTER: Hidden when disabled
{!disabled && (
  <DropdownMenu>
    <DropdownMenuTrigger>...</DropdownMenuTrigger>
    ...
  </DropdownMenu>
)}
```

### Fix 3: GPT-OSS Model Mapping (`server/routes.ts`)
```typescript
function mapModelName(friendlyName: string): string {
  const modelMap: Record<string, string> = {
    "llama3.2": "llama3.2:latest",
    "llama3.1": "llama3.1:latest",
    "gpt-oss-120b": "gpt-oss:120b",  // ✅ Correct mapping
    "gpt-oss-20b": "gpt-oss:20b",    // ✅ Correct mapping
    "deepseek-r1": "deepseek-r1:latest",
  };
  return modelMap[friendlyName] || friendlyName;
}
```

## 🎯 Summary

**To apply all fixes:**
```bash
# 1. Get latest code
git pull origin main

# 2. Rebuild Docker
docker-compose down
docker-compose up --build

# 3. Install GPT-OSS (if not already)
docker exec -it ollama ollama pull gpt-oss:20b

# 4. Test in browser
# - Send message → No {"chunk": ""}
# - Check "+" button → Hidden during generation
# - Use GPT-OSS 20B → Works without errors
```

All fixes are production-ready and architect-approved! 🚀
