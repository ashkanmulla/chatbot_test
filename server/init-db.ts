import { db } from "./db";
import { migrate } from "drizzle-orm/better-sqlite3/migrator";
import { sql } from "drizzle-orm";
import * as schema from "@shared/schema";

// Create all tables directly without migrations
export async function initializeDatabase() {
  try {
    console.log("🔄 Initializing SQLite database...");
    
    // Create users table
    db.run(sql`
      CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        email TEXT,
        role TEXT NOT NULL DEFAULT 'user',
        created_at INTEGER NOT NULL
      )
    `);

    // Create conversations table
    db.run(sql`
      CREATE TABLE IF NOT EXISTS conversations (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id),
        title TEXT,
        model TEXT NOT NULL DEFAULT 'llama3.2',
        created_at INTEGER NOT NULL,
        updated_at INTEGER NOT NULL
      )
    `);

    // Create messages table
    db.run(sql`
      CREATE TABLE IF NOT EXISTS messages (
        id TEXT PRIMARY KEY,
        conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        metadata TEXT,
        timestamp INTEGER NOT NULL
      )
    `);

    // Create documents table
    db.run(sql`
      CREATE TABLE IF NOT EXISTS documents (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id),
        filename TEXT NOT NULL,
        file_type TEXT NOT NULL,
        file_size INTEGER NOT NULL,
        file_path TEXT,
        content_hash TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'processing',
        chunk_count INTEGER DEFAULT 0,
        created_at INTEGER NOT NULL,
        processed_at INTEGER
      )
    `);

    // Create document_chunks table
    db.run(sql`
      CREATE TABLE IF NOT EXISTS document_chunks (
        id TEXT PRIMARY KEY,
        document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
        chunk_index INTEGER NOT NULL,
        content TEXT NOT NULL,
        metadata TEXT,
        created_at INTEGER NOT NULL
      )
    `);

    // Create feedback table
    db.run(sql`
      CREATE TABLE IF NOT EXISTS feedback (
        id TEXT PRIMARY KEY,
        message_id TEXT NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
        user_id TEXT NOT NULL REFERENCES users(id),
        rating INTEGER NOT NULL,
        comment TEXT,
        created_at INTEGER NOT NULL
      )
    `);

    // Create sessions table
    db.run(sql`
      CREATE TABLE IF NOT EXISTS sessions (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        expires_at INTEGER NOT NULL,
        created_at INTEGER NOT NULL
      )
    `);

    // Create questions_log table
    db.run(sql`
      CREATE TABLE IF NOT EXISTS questions_log (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL REFERENCES users(id),
        question_text TEXT NOT NULL,
        source TEXT NOT NULL DEFAULT 'chat_ui',
        created_at INTEGER NOT NULL
      )
    `);

    console.log("✅ SQLite database initialized successfully");
    
    // Create demo user (askan/askan)
    const demoUser = db.select().from(schema.users).where(sql`username = 'askan'`).get();
    if (!demoUser) {
      const bcrypt = await import("bcrypt");
      const hashedPassword = await bcrypt.hash("askan", 10);
      db.insert(schema.users).values({
        id: crypto.randomUUID(),
        username: "askan",
        password: hashedPassword,
        email: "askan@example.com",
        role: "admin",
        createdAt: new Date(),
      }).run();
      console.log("✅ Demo user created (askan/askan)");
    }

    return true;
  } catch (error) {
    console.error("❌ Failed to initialize database:", error);
    return false;
  }
}
