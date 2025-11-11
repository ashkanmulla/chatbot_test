import type { Request, Response, NextFunction } from "express";

// Simple session store (in production, use redis or database)
const sessions = new Map<string, { username: string; createdAt: number }>();

export function login(username: string, password: string): string | null {
  // Simple authentication check
  if (username === "askan" && password === "askan") {
    const sessionId = `session_${Date.now()}_${Math.random().toString(36)}`;
    sessions.set(sessionId, {
      username,
      createdAt: Date.now(),
    });
    return sessionId;
  }
  return null;
}

export function logout(sessionId: string): void {
  sessions.delete(sessionId);
}

export function validateSession(sessionId: string): boolean {
  const session = sessions.get(sessionId);
  if (!session) return false;
  
  // Session expires after 24 hours
  const maxAge = 24 * 60 * 60 * 1000;
  if (Date.now() - session.createdAt > maxAge) {
    sessions.delete(sessionId);
    return false;
  }
  
  return true;
}

export function authMiddleware(req: Request, res: Response, next: NextFunction) {
  const sessionId = req.headers['x-session-id'] as string;
  
  if (!sessionId || !validateSession(sessionId)) {
    return res.status(401).json({ error: "Unauthorized" });
  }
  
  next();
}
