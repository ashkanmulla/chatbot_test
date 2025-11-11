import type { Express } from "express";
import { createServer, type Server } from "http";
import { storage } from "./storage";
import { spawn } from "child_process";
import path from "path";

export async function registerRoutes(app: Express): Promise<Server> {
  // Chat API endpoint - streams responses from Ollama
  app.post("/api/chat", async (req, res) => {
    const { message, conversationId } = req.body;

    if (!message) {
      return res.status(400).json({ error: "Message is required" });
    }

    // Set headers for SSE (Server-Sent Events)
    res.setHeader("Content-Type", "text/event-stream");
    res.setHeader("Cache-Control", "no-cache");
    res.setHeader("Connection", "keep-alive");

    try {
      // Call Python RAG service
      const pythonProcess = spawn("python3", [
        path.join(__dirname, "ai", "chat_handler.py"),
        message,
      ]);

      pythonProcess.stdout.on("data", (data) => {
        const chunk = data.toString();
        res.write(`data: ${JSON.stringify({ chunk })}\n\n`);
      });

      pythonProcess.stderr.on("data", (data) => {
        console.error(`Python error: ${data}`);
      });

      pythonProcess.on("close", (code) => {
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

  // Upload documents for RAG
  app.post("/api/documents/upload", async (req, res) => {
    const { documents } = req.body;

    if (!documents || !Array.isArray(documents)) {
      return res.status(400).json({ error: "Documents array is required" });
    }

    // TODO: Process documents and add to FAISS
    res.json({ success: true, count: documents.length });
  });

  const httpServer = createServer(app);

  return httpServer;
}
