import type { Express} from "express";
import { createServer, type Server } from "http";
import { storage, initializeStorage } from "./storage";
import { spawn } from "child_process";
import path from "path";
import { fileURLToPath } from "url";
import multer from "multer";
import { readFileSync, writeFileSync } from "fs";
import crypto from "crypto";
import { authMiddleware, login, logout, initAuth } from "./auth";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const upload = multer({ dest: "database/temp/" });

// Model name mapping: Friendly UI names → Actual Ollama model names
function mapModelName(friendlyName: string): string {
  const modelMap: Record<string, string> = {
    "llama3.2": "llama3.2:latest",
    "llama3.1": "llama3.1:latest",
    "gpt-oss-120b": "gpt-oss:120b",  // OpenAI GPT-OSS 120B
    "gpt-oss-20b": "gpt-oss:20b",    // OpenAI GPT-OSS 20B (faster, lighter)
    "deepseek-r1": "deepseek-r1:latest",
  };
  
  // Return mapped name if exists, otherwise return original (for cloud models like gpt-4.1)
  return modelMap[friendlyName] || friendlyName;
}

export async function registerRoutes(app: Express): Promise<Server> {
  // Initialize storage first
  await initializeStorage();
  
  // Initialize authentication (create demo user if needed)
  await initAuth();
  
  // Login endpoint
  app.post("/api/auth/login", async (req, res) => {
    const { username, password } = req.body;
    const result = await login(username, password);
    
    if (result) {
      res.json({ success: true, sessionId: result.sessionId, userId: result.userId });
    } else {
      res.status(401).json({ error: "Invalid credentials" });
    }
  });

  // Logout endpoint
  app.post("/api/auth/logout", async (req, res) => {
    const sessionId = req.headers['x-session-id'] as string;
    if (sessionId) {
      await logout(sessionId);
    }
    res.json({ success: true });
  });

  // Get available models (Hybrid: Local Ollama + Cloud APIs)
  app.get("/api/models", async (req, res) => {
    try {
      const models = [
        // Local Ollama Models (Strict database-only answers!)
        {
          id: "llama3.2",
          name: "Llama 3.2 3B",
          description: "Fast, accurate for business queries",
          provider: "ollama",
          recommended: true
        },
        {
          id: "llama3.1",
          name: "Llama 3.1 8B",
          description: "Balanced performance & accuracy",
          provider: "ollama"
        },
        {
          id: "gpt-oss-20b",
          name: "GPT OSS 20B",
          description: "OpenAI's reasoning model (requires 16GB RAM, ~14GB download)",
          provider: "ollama"
        },
        {
          id: "gpt-oss-120b",
          name: "GPT OSS 120B",
          description: "Most powerful reasoning model (requires 80GB RAM, ~65GB download)",
          provider: "ollama"
        },
        {
          id: "deepseek-r1",
          name: "DeepSeek R1 8B",
          description: "Deep reasoning with visible steps",
          provider: "ollama"
        },
        
        // Cloud API Models (Require API keys in .env)
        {
          id: "gpt-4.1",
          name: "GPT-4.1",
          description: "OpenAI's latest model - requires OPENAI_API_KEY",
          provider: "openai",
          requiresApiKey: true
        },
        {
          id: "gemini-2.5-pro",
          name: "Gemini 2.5 Pro",
          description: "Google's powerful model - requires GEMINI_API_KEY",
          provider: "gemini",
          requiresApiKey: true
        }
      ];
      
      res.json({ models });
    } catch (error) {
      console.error("Get models error:", error);
      res.status(500).json({ error: "Failed to get models" });
    }
  });

  // Questions log endpoints
  app.post("/api/questions/log", authMiddleware, async (req, res) => {
    try {
      const userId = (req as any).userId;
      const { questionText, source } = req.body;
      
      await storage.logQuestion({
        userId,
        questionText,
        source: source || "chat_ui",
      });
      
      res.json({ success: true });
    } catch (error) {
      console.error("Log question error:", error);
      res.status(500).json({ error: "Failed to log question" });
    }
  });

  app.get("/api/questions/top", authMiddleware, async (req, res) => {
    try {
      const userId = (req as any).userId;
      const days = parseInt(req.query.days as string) || 30;
      const limit = parseInt(req.query.limit as string) || 6;
      
      const topQuestions = await storage.getTopQuestions(userId, days, limit);
      res.json(topQuestions);
    } catch (error) {
      console.error("Get top questions error:", error);
      res.status(500).json({ error: "Failed to get top questions" });
    }
  });

  // Conversation management endpoints (protected)
  app.post("/api/conversations", authMiddleware, async (req, res) => {
    try {
      const userId = (req as any).userId;
      const { model } = req.body;
      
      const conversation = await storage.createConversation({
        userId,
        model: model || "llama3.2",
        title: null,
      });
      
      res.json(conversation);
    } catch (error) {
      console.error("Create conversation error:", error);
      res.status(500).json({ error: "Failed to create conversation" });
    }
  });

  app.get("/api/conversations", authMiddleware, async (req, res) => {
    try {
      const userId = (req as any).userId;
      const conversations = await storage.getUserConversations(userId);
      res.json(conversations);
    } catch (error) {
      console.error("Get conversations error:", error);
      res.status(500).json({ error: "Failed to get conversations" });
    }
  });

  app.get("/api/conversations/:id", authMiddleware, async (req, res) => {
    try {
      const conversation = await storage.getConversation(req.params.id);
      if (!conversation) {
        return res.status(404).json({ error: "Conversation not found" });
      }
      
      // Check if user owns this conversation
      const userId = (req as any).userId;
      if (conversation.userId !== userId) {
        return res.status(403).json({ error: "Forbidden" });
      }
      
      res.json(conversation);
    } catch (error) {
      console.error("Get conversation error:", error);
      res.status(500).json({ error: "Failed to get conversation" });
    }
  });

  app.get("/api/conversations/:id/messages", authMiddleware, async (req, res) => {
    try {
      const conversation = await storage.getConversation(req.params.id);
      if (!conversation) {
        return res.status(404).json({ error: "Conversation not found" });
      }
      
      // Check if user owns this conversation
      const userId = (req as any).userId;
      if (conversation.userId !== userId) {
        return res.status(403).json({ error: "Forbidden" });
      }
      
      const messages = await storage.getConversationMessages(req.params.id);
      res.json(messages);
    } catch (error) {
      console.error("Get messages error:", error);
      res.status(500).json({ error: "Failed to get messages" });
    }
  });

  // Chat API endpoint - streams responses from Ollama (protected)
  app.post("/api/chat", authMiddleware, async (req, res) => {
    const { message, conversationId, model, useWebSearch } = req.body;

    if (!message) {
      return res.status(400).json({ error: "Message is required" });
    }

    const userId = (req as any).userId;
    let convId = conversationId;
    
    // If no conversation ID provided, create a new conversation
    if (!convId) {
      try {
        // Map friendly model name to actual Ollama name
        const actualModel = mapModelName(model || "llama3.2");
        const newConv = await storage.createConversation({
          userId,
          model: actualModel,
          title: message.substring(0, 50),
        });
        convId = newConv.id;
      } catch (error) {
        console.error("Failed to create conversation:", error);
        return res.status(500).json({ error: "Failed to create conversation" });
      }
    } else {
      // CRITICAL SECURITY: Verify conversation ownership before accessing
      try {
        const conversation = await storage.getConversation(convId);
        if (!conversation) {
          return res.status(404).json({ error: "Conversation not found" });
        }
        if (conversation.userId !== userId) {
          return res.status(403).json({ error: "Forbidden: You don't own this conversation" });
        }
      } catch (error) {
        console.error("Failed to verify conversation:", error);
        return res.status(500).json({ error: "Failed to verify conversation" });
      }
    }

    // Set headers for SSE (Server-Sent Events)
    res.setHeader("Content-Type", "text/event-stream");
    res.setHeader("Cache-Control", "no-cache");
    res.setHeader("Connection", "keep-alive");

    try {
      // Get conversation history for context (before adding current message)
      const history = await storage.getConversationHistory(convId);
      const historyJson = JSON.stringify(history);
      
      // Add user message to conversation history (after retrieving history)
      await storage.addToConversationHistory(convId, "user", message);
      
      // Log the question for "Most Asked Questions" feature
      try {
        await storage.logQuestion({
          userId,
          questionText: message,
          source: "chat_ui",
        });
      } catch (logError) {
        console.error("Failed to log question (non-fatal):", logError);
        // Continue processing even if logging fails
      }
      
      // Send thinking indicator for web search
      if (useWebSearch) {
        res.write(`data: ${JSON.stringify({ reasoning: "Searching the web..." })}\n\n`);
      } else {
        res.write(`data: ${JSON.stringify({ reasoning: "Thinking..." })}\n\n`);
      }
      
      // Map friendly model name to actual Ollama name before calling Python
      const actualModel = mapModelName(model || "llama3.2");
      
      // Call Python RAG service with conversation history and user ID for multi-tenant isolation
      const pythonProcess = spawn("python3", [
        path.join(__dirname, "ai", "chat_handler.py"),
        message,
        actualModel,
        historyJson,
        userId,  // Pass userId for multi-tenant RAG filtering
        useWebSearch ? "1" : "0", // Pass web search flag (5th argument)
      ]);

      let buffer = "";
      let assistantResponse = "";
      
      pythonProcess.stdout.on("data", (data) => {
        const text = data.toString();
        buffer += text;
        
        // Process complete lines
        const lines = buffer.split('\n');
        buffer = lines.pop() || ""; // Keep incomplete line in buffer
        
        for (const line of lines) {
          // Skip only completely empty lines, preserve whitespace-only lines (spaces, newlines, etc.)
          if (line.length === 0) continue;
          
          // Try to parse as JSON (reasoning events or Ollama response)
          try {
            const jsonData = JSON.parse(line);
            if (jsonData.reasoning) {
              // Forward complete reasoning event with ALL metadata (step_type, query, tables, etc.)
              res.write(`data: ${JSON.stringify(jsonData)}\n\n`);
            } else if (jsonData.response || jsonData.chunk || jsonData.message) {
              // Extract actual content from Ollama or handler response
              const content = jsonData.response || jsonData.chunk || jsonData.message;
              // Skip only completely empty strings (but preserve whitespace like spaces/newlines)
              if (content !== undefined && content !== null && content.length > 0) {
                assistantResponse += content;
                res.write(`data: ${JSON.stringify({ chunk: content })}\n\n`);
              }
            } else {
              // Unknown JSON structure, send as is (if not empty)
              if (line.length > 0) {
                res.write(`data: ${JSON.stringify({ chunk: line })}\n\n`);
              }
            }
          } catch {
            // Not JSON, send as regular chunk
            assistantResponse += line;
            res.write(`data: ${JSON.stringify({ chunk: line })}\n\n`);
          }
        }
      });

      pythonProcess.stderr.on("data", (data) => {
        console.error(`Python error: ${data}`);
      });

      pythonProcess.on("close", async (code) => {
        // Save assistant response to conversation history
        if (assistantResponse && !assistantResponse.startsWith("⚠️")) {
          await storage.addToConversationHistory(convId, "assistant", assistantResponse);
        }
        
        res.write(`data: ${JSON.stringify({ done: true })}\n\n`);
        res.end();
      });

      req.on("close", () => {
        pythonProcess.kill();
      });
    } catch (error) {
      console.error("Chat error:", error);
      res.write(
        `data: ${JSON.stringify({ error: "Failed to process message" })}\n\n`
      );
      res.end();
    }
  });

  // Health check endpoint
  app.get("/api/health", (req, res) => {
    res.json({ status: "ok", timestamp: new Date().toISOString() });
  });

  // Upload text documents for RAG (protected) - used by ChatInputNew
  app.post("/api/documents/upload", authMiddleware, async (req, res) => {
    const { documents, filename } = req.body;
    const userId = (req as any).userId;

    if (!documents || !Array.isArray(documents)) {
      return res.status(400).json({ error: "Documents array is required" });
    }

    try {
      // Combine documents and calculate metadata
      const combinedContent = documents.join("\n\n");
      const contentBuffer = Buffer.from(combinedContent, 'utf-8');
      const fileSize = contentBuffer.length;
      const contentHash = crypto.createHash('sha256').update(contentBuffer).digest('hex');
      
      // Create document record in database with all required fields
      const documentRecord = await storage.createDocument({
        userId,
        filename: filename || "uploaded_text.txt",
        fileType: "txt",  // Use fileType not format
        fileSize,
        contentHash,
        status: "processing",
      });

      // Prepare document for Python processing
      const fileDocument = {
        id: documentRecord.id,
        content: combinedContent,
        filename: documentRecord.filename,
        format: "txt",
      };

      // Process with new RAG pipeline (includes persistence + multi-tenancy)
      const pythonProcess = spawn("python3", [
        path.join(__dirname, "ai", "process_upload.py"),
        JSON.stringify([fileDocument]),  // Wrap in array for consistency
        userId.toString(),
      ]);

      let stdout = "";
      let stderr = "";

      pythonProcess.stdout.on("data", (data) => {
        stdout += data.toString();
      });

      pythonProcess.stderr.on("data", (data) => {
        stderr += data.toString();
        console.error("Python stderr:", data.toString());
      });

      pythonProcess.on("close", async (code) => {
        if (code === 0) {
          try {
            // Parse chunks from Python output
            const result = JSON.parse(stdout);
            
            // Save chunks to database
            if (result.chunks && result.chunks[documentRecord.id]) {
              await storage.createDocumentChunks(result.chunks[documentRecord.id]);
            }
            
            // Update document status to completed
            await storage.updateDocumentStatus(documentRecord.id, "completed");
            
            res.json({ 
              success: true, 
              documentId: documentRecord.id,
              filename: documentRecord.filename,
              count: documents.length 
            });
          } catch (error) {
            console.error("Failed to save chunks:", error);
            await storage.updateDocumentStatus(documentRecord.id, "failed");
            res.status(500).json({ error: "Failed to save document chunks" });
          }
        } else {
          console.error("Python processing failed:", stderr);
          await storage.updateDocumentStatus(documentRecord.id, "failed");
          res.status(500).json({ error: "Failed to process documents" });
        }
      });
    } catch (error) {
      console.error("Upload error:", error);
      res.status(500).json({ error: "Failed to process documents" });
    }
  });

  // Multi-file upload endpoint (protected)
  app.post("/api/documents/upload-files", authMiddleware, upload.array("files", 10), async (req, res) => {
    try {
      const files = req.files as Express.Multer.File[];
      const userId = (req as any).userId;
      
      if (!files || files.length === 0) {
        return res.status(400).json({ error: "No files provided" });
      }

      // Process files and create document records
      const documentRecords: any[] = [];
      const fileDocuments: any[] = [];
      
      for (const file of files) {
        // Validate file type
        const allowedTypes = ['.pdf', '.docx', '.xlsx', '.html', '.txt', '.csv', '.md', '.zip'];
        const fileExt = path.extname(file.originalname).toLowerCase();
        if (!allowedTypes.includes(fileExt)) {
          return res.status(400).json({ 
            error: `Unsupported file type: ${fileExt}. Allowed types: ${allowedTypes.join(', ')}`
          });
        }
        
        // Validate file size (max 50MB)
        const maxSize = 50 * 1024 * 1024;
        if (file.size > maxSize) {
          return res.status(400).json({ 
            error: `File too large: ${file.originalname}. Maximum size is 50MB.`
          });
        }
        
        const content = readFileSync(file.path);
        const hash = crypto.createHash('sha256').update(content).digest('hex');
        
        // Sanitize filename to prevent path traversal
        const safeName = path.basename(file.originalname);
        const filename = `${hash}_${safeName}`;
        const destinationPath = path.join("database", filename);
        
        // Move file to permanent location
        writeFileSync(destinationPath, content);
        
        // Create document record
        const document = await storage.createDocument({
          userId,
          filename: safeName,
          fileType: fileExt,
          fileSize: file.size,
          filePath: destinationPath,
          contentHash: hash,
          status: "processing",
          chunkCount: 0,
        });
        
        documentRecords.push(document);
        
        // Prepare for Python processing
        fileDocuments.push({
          documentId: document.id,
          filePath: destinationPath,
          filename: safeName,
        });
      }

      // Process files with Python to extract chunks and add to vector store
      const pythonProcess = spawn("python3", [
        path.join(__dirname, "ai", "process_upload.py"),
        JSON.stringify(fileDocuments),
        userId,
      ]);

      let pythonOutput = "";
      
      pythonProcess.stdout.on("data", (data) => {
        pythonOutput += data.toString();
      });

      pythonProcess.stderr.on("data", (data) => {
        console.error(`Python error: ${data}`);
      });

      pythonProcess.on("close", async (code) => {
        try {
          if (code === 0) {
            // Parse Python output
            const result = JSON.parse(pythonOutput);
            
            if (result.success) {
              // Persist chunks to database and update document status
              let totalChunks = 0;
              
              for (const doc of documentRecords) {
                const chunks = result.chunks_by_document[doc.id];
                
                if (chunks && chunks.length > 0) {
                  // Save chunks to database
                  await storage.createDocumentChunks(chunks);
                  
                  // Update document status to completed
                  await storage.updateDocumentStatus(doc.id, "completed", chunks.length);
                  totalChunks += chunks.length;
                } else {
                  // No chunks extracted - mark as failed
                  await storage.updateDocumentStatus(doc.id, "failed", 0);
                }
              }
              
              res.json({
                success: true,
                count: files.length,
                chunks: totalChunks,
                processed: result.processed_files,
                errors: result.errors,
              });
            } else {
              // Processing failed - mark all documents as failed
              for (const doc of documentRecords) {
                await storage.updateDocumentStatus(doc.id, "failed", 0);
              }
              res.status(500).json({ error: result.error || "Processing failed" });
            }
          } else {
            // Python process failed - mark all documents as failed
            for (const doc of documentRecords) {
              await storage.updateDocumentStatus(doc.id, "failed", 0);
            }
            res.status(500).json({ error: "Failed to process files" });
          }
        } catch (error) {
          console.error("Post-processing error:", error);
          // Mark all documents as failed on error
          for (const doc of documentRecords) {
            await storage.updateDocumentStatus(doc.id, "failed", 0);
          }
          res.status(500).json({ error: "Failed to complete processing" });
        }
      });
    } catch (error) {
      console.error("Upload error:", error);
      res.status(500).json({ error: "Upload failed" });
    }
  });

  const httpServer = createServer(app);

  return httpServer;
}
