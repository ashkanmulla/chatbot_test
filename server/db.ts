import { drizzle } from 'drizzle-orm/better-sqlite3';
import Database from 'better-sqlite3';
import * as schema from "@shared/schema";
import path from "path";
import fs from "fs";

// Ensure database directory exists
const dbDir = path.join(process.cwd(), "database");
if (!fs.existsSync(dbDir)) {
  fs.mkdirSync(dbDir, { recursive: true });
}

// SQLite database file path
const dbPath = path.join(dbDir, "pulseai.db");

// Create SQLite connection
const sqlite = new Database(dbPath);

// Enable WAL mode for better concurrent access (critical for 10k+ file ingestion)
sqlite.pragma('journal_mode = WAL');

// Enable foreign keys
sqlite.pragma('foreign_keys = ON');

// Create Drizzle instance
export const db = drizzle(sqlite, { schema });

console.log("✅ SQLite database connected at:", dbPath);
console.log("📊 Excel data will be saved to local SQLite database");

// Export null pool for compatibility with existing code
export const pool = null;
