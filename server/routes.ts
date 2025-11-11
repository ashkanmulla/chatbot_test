import type { Express} from "express";
import { createServer, type Server } from "http";
import { storage } from "./storage";
import { spawn } from "child_process";
import path from "path";
import { fileURLToPath } from "url";
import multer from "multer";
import { readFileSync, writeFileSync } from "fs";
import crypto from "crypto";
import { authMiddleware, login, logout } from "./auth";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const upload = multer({ dest: "database/temp/" });

export async function registerRoutes(app: Express): Promise<Server> {
  // Login endpoint
  app.post("/api/auth/login", (req, res) => {
    const { username, password } = req.body;
    const sessionId = login(username, password);
    
    if (sessionId) {
      res.json({ success: true, sessionId });
    } else {
      res.status(401).json({ error: "Invalid credentials" });
    }
  });

  // Logout endpoint
  app.post("/api/auth/logout", (req, res) => {
    const sessionId = req.headers['x-session-id'] as string;
    if (sessionId) {
      logout(sessionId);
    }
    res.json({ success: true });
  });

  // Chat API endpoint - streams responses from Ollama (protected)
  app.post("/api/chat", authMiddleware, async (req, res) => {
    const { message, conversationId, model } = req.body;

    if (!message) {
      return res.status(400).json({ error: "Message is required" });
    }

    const convId = conversationId || "default";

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
      
      // Call Python RAG service with conversation history
      const pythonProcess = spawn("python3", [
        path.join(__dirname, "ai", "chat_handler.py"),
        message,
        model || "llama3.2",
        historyJson,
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
          if (!line.trim()) continue;
          
          // Try to parse as JSON (reasoning events or Ollama response)
          try {
            const jsonData = JSON.parse(line);
            if (jsonData.reasoning) {
              // Forward reasoning event
              res.write(`data: ${JSON.stringify({ reasoning: jsonData.reasoning })}\n\n`);
            } else if (jsonData.response || jsonData.chunk || jsonData.message) {
              // Extract actual content from Ollama or handler response
              const content = jsonData.response || jsonData.chunk || jsonData.message;
              assistantResponse += content;
              res.write(`data: ${JSON.stringify({ chunk: content })}\n\n`);
            } else {
              // Unknown JSON structure, send as is
              res.write(`data: ${JSON.stringify({ chunk: line })}\n\n`);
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

  // Upload documents for RAG (protected)
  app.post("/api/documents/upload", authMiddleware, async (req, res) => {
    const { documents, filename } = req.body;

    if (!documents || !Array.isArray(documents)) {
      return res.status(400).json({ error: "Documents array is required" });
    }

    try {
      // Save documents and process them with Python
      const pythonProcess = spawn("python3", [
        path.join(__dirname, "ai", "vector_store.py"),
        "add",
        JSON.stringify(documents),
      ]);

      pythonProcess.on("close", (code) => {
        if (code === 0) {
          res.json({ success: true, count: documents.length });
        } else {
          res.status(500).json({ error: "Failed to process documents" });
        }
      });
    } catch (error) {
      res.status(500).json({ error: "Failed to process documents" });
    }
  });

  // Multi-file upload endpoint (protected)
  app.post("/api/documents/upload-files", authMiddleware, upload.array("files", 10), async (req, res) => {
    try {
      const files = req.files as Express.Multer.File[];
      
      if (!files || files.length === 0) {
        return res.status(400).json({ error: "No files provided" });
      }

      // Move files to database folder with hash-based deduplication
      const processedFiles: string[] = [];
      
      for (const file of files) {
        const content = readFileSync(file.path);
        const hash = crypto.createHash('sha256').update(content).digest('hex');
        
        // Sanitize filename to prevent path traversal
        const safeName = path.basename(file.originalname);
        const filename = `${hash}_${safeName}`;
        const destinationPath = path.join("database", filename);
        
        writeFileSync(destinationPath, content);
        processedFiles.push(destinationPath);
      }

      // Process files with Python vector store
      const pythonProcess = spawn("python3", [
        path.join(__dirname, "ai", "vector_store.py"),
        "add-files",
        JSON.stringify(processedFiles),
      ]);

      pythonProcess.on("close", (code) => {
        if (code === 0) {
          res.json({ success: true, count: files.length });
        } else {
          res.status(500).json({ error: "Failed to index files" });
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
