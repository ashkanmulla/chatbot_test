# Fix for MacBook - Manual Code Changes

## 🔍 Root Cause

The code fixes are **in this Replit environment**, but your MacBook has the **old code**. You need to manually update 2 files on your MacBook.

## 📝 Fix 1: Remove `{"chunk": ""}` from Responses

### File: `server/routes.ts`

Find line ~323 (around the "Process complete lines" section) and make these changes:

**FIND THIS (around line 323):**
```typescript
        for (const line of lines) {
          if (!line.trim()) continue;
```

**REPLACE WITH:**
```typescript
        for (const line of lines) {
          // Skip only completely empty lines, preserve whitespace-only lines (spaces, newlines, etc.)
          if (line.length === 0) continue;
```

**FIND THIS (around line 334):**
```typescript
            } else if (jsonData.response || jsonData.chunk || jsonData.message) {
              // Extract actual content from Ollama or handler response
              const content = jsonData.response || jsonData.chunk || jsonData.message;
              assistantResponse += content;
              res.write(`data: ${JSON.stringify({ chunk: content })}\n\n`);
```

**REPLACE WITH:**
```typescript
            } else if (jsonData.response || jsonData.chunk || jsonData.message) {
              // Extract actual content from Ollama or handler response
              const content = jsonData.response || jsonData.chunk || jsonData.message;
              // Skip only completely empty strings (but preserve whitespace like spaces/newlines)
              if (content !== undefined && content !== null && content.length > 0) {
                assistantResponse += content;
                res.write(`data: ${JSON.stringify({ chunk: content })}\n\n`);
              }
```

**FIND THIS (around line 342):**
```typescript
            } else {
              // Unknown JSON structure, send as is
              res.write(`data: ${JSON.stringify({ chunk: line })}\n\n`);
            }
```

**REPLACE WITH:**
```typescript
            } else {
              // Unknown JSON structure, send as is (if not empty)
              if (line.length > 0) {
                res.write(`data: ${JSON.stringify({ chunk: line })}\n\n`);
              }
            }
```

## 📝 Fix 2: Hide Attach Button During Generation

### File: `client/src/components/ChatInputNew.tsx`

Find the DropdownMenu section (around line 128) and make this change:

**FIND THIS (around line 128):**
```typescript
          <div className="relative flex items-center gap-1.5 md:gap-2 bg-background rounded-full border border-border shadow-sm px-3 md:px-4 py-2 sm:py-2.5 lg:py-3 focus-within:border-primary transition-colors">
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button
```

**REPLACE WITH:**
```typescript
          <div className="relative flex items-center gap-1.5 md:gap-2 bg-background rounded-full border border-border shadow-sm px-3 md:px-4 py-2 sm:py-2.5 lg:py-3 focus-within:border-primary transition-colors">
            {!disabled && (
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button
```

**FIND THE CLOSING TAG (around line 222):**
```typescript
              </DropdownMenuContent>
            </DropdownMenu>
            <input
```

**REPLACE WITH:**
```typescript
              </DropdownMenuContent>
            </DropdownMenu>
            )}
            <input
```

## 🔧 Fix 3: Install GPT-OSS 20B

Your container name is `pulseai-ollama`, not `ollama`. Use these commands:

```bash
# Check what models are installed
docker exec -it pulseai-ollama ollama list

# Install GPT-OSS 20B (14GB download)
docker exec -it pulseai-ollama ollama pull gpt-oss:20b

# Verify installation
docker exec -it pulseai-ollama ollama list
# Should show: gpt-oss:20b
```

## 🚀 Apply Changes

After making the code changes:

```bash
# Navigate to your project folder
cd ~/Desktop/ceo-saturday

# Rebuild Docker
docker-compose down
docker-compose up --build

# In another terminal, install GPT-OSS
docker exec -it pulseai-ollama ollama pull gpt-oss:20b
```

## ✅ Test

1. **Test empty chunk fix:**
   - Send: "Hi"
   - ✅ Should see clean response, NO `{"chunk": ""}` at end

2. **Test attach button:**
   - Send a message
   - ✅ "+" button should disappear while generating

3. **Test GPT-OSS:**
   - Select "GPT OSS 20B" from model dropdown
   - Send: "What is AI?"
   - ✅ Should get response, NO 500 errors

## 📊 Summary of Changes

| File | Lines Changed | What It Fixes |
|------|--------------|---------------|
| `server/routes.ts` | 323, 334-340, 342-345 | Removes `{"chunk": ""}` while preserving formatting |
| `client/src/components/ChatInputNew.tsx` | 128, 223 | Hides "+" button during generation |
| Docker commands | - | Uses correct container name `pulseai-ollama` |

All done! 🎉
