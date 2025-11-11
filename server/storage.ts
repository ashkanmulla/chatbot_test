import { type User, type InsertUser } from "@shared/schema";
import { randomUUID } from "crypto";

// Conversation message interface
export interface ConversationMessage {
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
}

// modify the interface with any CRUD methods
// you might need

export interface IStorage {
  getUser(id: string): Promise<User | undefined>;
  getUserByUsername(username: string): Promise<User | undefined>;
  createUser(user: InsertUser): Promise<User>;
  
  // Conversation history methods
  getConversationHistory(conversationId: string): Promise<ConversationMessage[]>;
  addToConversationHistory(conversationId: string, role: "user" | "assistant", content: string): Promise<void>;
  clearConversationHistory(conversationId: string): Promise<void>;
}

export class MemStorage implements IStorage {
  private users: Map<string, User>;
  private conversations: Map<string, ConversationMessage[]>;

  constructor() {
    this.users = new Map();
    this.conversations = new Map();
  }

  async getUser(id: string): Promise<User | undefined> {
    return this.users.get(id);
  }

  async getUserByUsername(username: string): Promise<User | undefined> {
    return Array.from(this.users.values()).find(
      (user) => user.username === username,
    );
  }

  async createUser(insertUser: InsertUser): Promise<User> {
    const id = randomUUID();
    const user: User = { ...insertUser, id };
    this.users.set(id, user);
    return user;
  }

  async getConversationHistory(conversationId: string): Promise<ConversationMessage[]> {
    const history = this.conversations.get(conversationId) || [];
    // Return last 10 messages for context window
    return history.slice(-10);
  }

  async addToConversationHistory(conversationId: string, role: "user" | "assistant", content: string): Promise<void> {
    if (!this.conversations.has(conversationId)) {
      this.conversations.set(conversationId, []);
    }
    
    const messages = this.conversations.get(conversationId)!;
    messages.push({
      role,
      content,
      timestamp: new Date()
    });
    
    // Keep only last 20 messages to prevent memory bloat
    if (messages.length > 20) {
      this.conversations.set(conversationId, messages.slice(-20));
    }
  }

  async clearConversationHistory(conversationId: string): Promise<void> {
    this.conversations.delete(conversationId);
  }
}

export const storage = new MemStorage();
