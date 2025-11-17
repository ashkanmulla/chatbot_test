import type { Request, Response, NextFunction } from "express";
import { storage } from "./storage";
import bcrypt from "bcrypt";
import crypto from "crypto";

// Ensure demo user exists
async function ensureDemoUser() {
  try {
    const existingUser = await storage.getUserByUsername("Shaista");
    if (!existingUser) {
      const hashedPassword = await bcrypt.hash("shaista", 10);
      await storage.createUser({
        username: "Shaista",
        password: hashedPassword,
        email: "shaista@ceochatbot.local",
        role: "admin",
      });
      console.log("✓ Demo user created: Shaista/shaista");
    }
  } catch (error) {
    console.error("Failed to create demo user:", error);
  }
}

// Track if cleanup interval has been started
let cleanupIntervalStarted = false;

// Export initialization function to be called after storage is ready
export async function initAuth() {
  await ensureDemoUser();
  
  // Start session cleanup interval (only once)
  if (!cleanupIntervalStarted) {
    cleanupIntervalStarted = true;
    setInterval(async () => {
      try {
        await storage.cleanupExpiredSessions();
      } catch (error) {
        console.error("Failed to cleanup sessions:", error);
      }
    }, 60 * 60 * 1000);
  }
}

export async function login(username: string, password: string): Promise<{ sessionId: string; userId: string } | null> {
  try {
    const user = await storage.getUserByUsername(username);
    if (!user) return null;

    const isValid = await bcrypt.compare(password, user.password);
    if (!isValid) return null;

    // Create session with 24-hour expiration (using cryptographically secure random)
    const sessionId = `session_${crypto.randomUUID()}`;
    const expiresAt = new Date(Date.now() + 24 * 60 * 60 * 1000);
    
    await storage.createSession({
      id: sessionId,
      userId: user.id,
      expiresAt,
    });

    return { sessionId, userId: user.id };
  } catch (error) {
    console.error("Login error:", error);
    return null;
  }
}

export async function logout(sessionId: string): Promise<void> {
  try {
    await storage.deleteSession(sessionId);
  } catch (error) {
    console.error("Logout error:", error);
  }
}

export async function validateSession(sessionId: string): Promise<{ userId: string } | null> {
  try {
    const session = await storage.getSession(sessionId);
    if (!session) return null;

    // Check if session is expired
    if (session.expiresAt < new Date()) {
      await storage.deleteSession(sessionId);
      return null;
    }

    return { userId: session.userId };
  } catch (error) {
    console.error("Session validation error:", error);
    return null;
  }
}

export async function authMiddleware(req: Request, res: Response, next: NextFunction) {
  const sessionId = req.headers['x-session-id'] as string;

  if (!sessionId) {
    return res.status(401).json({ error: "Unauthorized" });
  }

  const session = await validateSession(sessionId);
  if (!session) {
    return res.status(401).json({ error: "Unauthorized" });
  }

  // Attach userId to request for use in routes
  (req as any).userId = session.userId;
  next();
}
