import { 
  type User, 
  type InsertUser, 
  type Conversation, 
  type InsertConversation,
  type Message,
  type InsertMessage,
  type Document,
  type InsertDocument,
  type DocumentChunk,
  type InsertDocumentChunk,
  type Session,
  type InsertSession,
  type QuestionLog,
  type InsertQuestionLog,
  users,
  conversations,
  messages,
  documents,
  documentChunks,
  sessions,
  questionsLog,
} from "@shared/schema";
import { db } from "./db";
import { eq, desc, lt, sql, gte } from "drizzle-orm";
import crypto from "crypto";

// Conversation message interface for compatibility
export interface ConversationMessage {
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
}

export interface IStorage {
  // User methods
  getUser(id: string): Promise<User | undefined>;
  getUserByUsername(username: string): Promise<User | undefined>;
  createUser(user: InsertUser): Promise<User>;
  
  // Session methods
  createSession(session: InsertSession): Promise<Session>;
  getSession(id: string): Promise<Session | undefined>;
  deleteSession(id: string): Promise<void>;
  cleanupExpiredSessions(): Promise<void>;
  
  // Conversation methods
  getConversation(id: string): Promise<Conversation | undefined>;
  createConversation(conversation: InsertConversation): Promise<Conversation>;
  getUserConversations(userId: string): Promise<Conversation[]>;
  updateConversationTitle(id: string, title: string): Promise<void>;
  
  // Message methods  
  getConversationMessages(conversationId: string): Promise<Message[]>;
  addMessage(message: InsertMessage): Promise<Message>;
  
  // Legacy conversation history methods (for backward compatibility)
  getConversationHistory(conversationId: string): Promise<ConversationMessage[]>;
  addToConversationHistory(conversationId: string, role: "user" | "assistant", content: string): Promise<void>;
  clearConversationHistory(conversationId: string): Promise<void>;
  
  // Document methods
  createDocument(document: InsertDocument): Promise<Document>;
  getUserDocuments(userId: string): Promise<Document[]>;
  getDocument(id: string): Promise<Document | undefined>;
  updateDocumentStatus(id: string, status: string, chunkCount?: number): Promise<void>;
  createDocumentChunk(chunk: InsertDocumentChunk): Promise<DocumentChunk>;
  createDocumentChunks(chunks: InsertDocumentChunk[]): Promise<DocumentChunk[]>;
  getDocumentChunks(documentId: string): Promise<DocumentChunk[]>;
  
  // Questions log methods
  logQuestion(question: InsertQuestionLog): Promise<QuestionLog>;
  getTopQuestions(userId: string, days: number, limit: number): Promise<Array<{ questionText: string; count: number }>>;
}

// In-memory storage implementation (no database required)
export class MemStorage implements IStorage {
  private users: Map<string, User> = new Map();
  private sessions: Map<string, Session> = new Map();
  private conversations: Map<string, Conversation> = new Map();
  private messages: Map<string, Message[]> = new Map();
  private documents: Map<string, Document> = new Map();
  private documentChunks: Map<string, DocumentChunk[]> = new Map();

  // User methods
  async getUser(id: string): Promise<User | undefined> {
    return this.users.get(id);
  }

  async getUserByUsername(username: string): Promise<User | undefined> {
    for (const user of Array.from(this.users.values())) {
      if (user.username === username) return user;
    }
    return undefined;
  }

  async createUser(insertUser: InsertUser): Promise<User> {
    const user: User = {
      id: crypto.randomUUID(),
      username: insertUser.username,
      password: insertUser.password,
      email: insertUser.email || null,
      role: insertUser.role || "user",
      createdAt: new Date(),
    };
    this.users.set(user.id, user);
    return user;
  }

  // Session methods
  async createSession(session: InsertSession): Promise<Session> {
    const newSession: Session = {
      id: session.id,
      userId: session.userId,
      expiresAt: session.expiresAt,
      createdAt: new Date(),
    };
    this.sessions.set(newSession.id, newSession);
    return newSession;
  }

  async getSession(id: string): Promise<Session | undefined> {
    return this.sessions.get(id);
  }

  async deleteSession(id: string): Promise<void> {
    this.sessions.delete(id);
  }

  async cleanupExpiredSessions(): Promise<void> {
    const now = new Date();
    for (const [id, session] of Array.from(this.sessions.entries())) {
      if (session.expiresAt < now) {
        this.sessions.delete(id);
      }
    }
  }

  // Conversation methods
  async getConversation(id: string): Promise<Conversation | undefined> {
    return this.conversations.get(id);
  }

  async createConversation(conversation: InsertConversation): Promise<Conversation> {
    const newConversation: Conversation = {
      id: crypto.randomUUID(),
      userId: conversation.userId,
      title: conversation.title || null,
      model: conversation.model || "llama3.2",
      createdAt: new Date(),
      updatedAt: new Date(),
    };
    this.conversations.set(newConversation.id, newConversation);
    this.messages.set(newConversation.id, []);
    return newConversation;
  }

  async getUserConversations(userId: string): Promise<Conversation[]> {
    const userConversations: Conversation[] = [];
    for (const conversation of Array.from(this.conversations.values())) {
      if (conversation.userId === userId) {
        userConversations.push(conversation);
      }
    }
    return userConversations.sort((a, b) => b.updatedAt.getTime() - a.updatedAt.getTime());
  }

  async updateConversationTitle(id: string, title: string): Promise<void> {
    const conversation = this.conversations.get(id);
    if (conversation) {
      conversation.title = title;
      conversation.updatedAt = new Date();
    }
  }

  // Message methods
  async getConversationMessages(conversationId: string): Promise<Message[]> {
    return this.messages.get(conversationId) || [];
  }

  async addMessage(message: InsertMessage): Promise<Message> {
    const newMessage: Message = {
      id: crypto.randomUUID(),
      conversationId: message.conversationId,
      role: message.role,
      content: message.content,
      metadata: message.metadata ?? {},
      timestamp: new Date(),
    };
    
    const msgs = this.messages.get(message.conversationId) || [];
    msgs.push(newMessage);
    this.messages.set(message.conversationId, msgs);
    
    // Update conversation timestamp
    const conversation = this.conversations.get(message.conversationId);
    if (conversation) {
      conversation.updatedAt = new Date();
    }
    
    return newMessage;
  }

  // Legacy conversation history methods
  async getConversationHistory(conversationId: string): Promise<ConversationMessage[]> {
    const msgs = await this.getConversationMessages(conversationId);
    return msgs.slice(-10).map(m => ({
      role: m.role as "user" | "assistant",
      content: m.content,
      timestamp: m.timestamp,
    }));
  }

  async addToConversationHistory(conversationId: string, role: "user" | "assistant", content: string): Promise<void> {
    await this.addMessage({
      conversationId,
      role,
      content,
      metadata: null,
    });
  }

  async clearConversationHistory(conversationId: string): Promise<void> {
    this.messages.set(conversationId, []);
  }

  // Document methods
  async createDocument(document: InsertDocument): Promise<Document> {
    const newDocument: Document = {
      id: crypto.randomUUID(),
      userId: document.userId,
      filename: document.filename,
      fileType: document.fileType,
      fileSize: document.fileSize,
      filePath: document.filePath || null,
      contentHash: document.contentHash,
      status: document.status || "processing",
      chunkCount: document.chunkCount || 0,
      createdAt: new Date(),
      processedAt: null,
    };
    this.documents.set(newDocument.id, newDocument);
    this.documentChunks.set(newDocument.id, []);
    return newDocument;
  }

  async getUserDocuments(userId: string): Promise<Document[]> {
    const userDocs: Document[] = [];
    for (const doc of Array.from(this.documents.values())) {
      if (doc.userId === userId) {
        userDocs.push(doc);
      }
    }
    return userDocs.sort((a, b) => b.createdAt.getTime() - a.createdAt.getTime());
  }

  async getDocument(id: string): Promise<Document | undefined> {
    return this.documents.get(id);
  }

  async updateDocumentStatus(id: string, status: string, chunkCount?: number): Promise<void> {
    const document = this.documents.get(id);
    if (document) {
      document.status = status;
      document.processedAt = new Date();
      if (chunkCount !== undefined) {
        document.chunkCount = chunkCount;
      }
    }
  }

  async createDocumentChunk(chunk: InsertDocumentChunk): Promise<DocumentChunk> {
    const newChunk: DocumentChunk = {
      id: crypto.randomUUID(),
      documentId: chunk.documentId,
      chunkIndex: chunk.chunkIndex,
      content: chunk.content,
      metadata: chunk.metadata ?? {},
      createdAt: new Date(),
    };
    
    const chunks = this.documentChunks.get(chunk.documentId) || [];
    chunks.push(newChunk);
    this.documentChunks.set(chunk.documentId, chunks);
    
    return newChunk;
  }

  async createDocumentChunks(chunks: InsertDocumentChunk[]): Promise<DocumentChunk[]> {
    const newChunks: DocumentChunk[] = [];
    for (const chunk of chunks) {
      newChunks.push(await this.createDocumentChunk(chunk));
    }
    return newChunks;
  }

  async getDocumentChunks(documentId: string): Promise<DocumentChunk[]> {
    const chunks = this.documentChunks.get(documentId) || [];
    return chunks.sort((a, b) => a.chunkIndex - b.chunkIndex);
  }
  
  // Questions log methods
  private questionsLog: Map<string, QuestionLog> = new Map();
  
  async logQuestion(question: InsertQuestionLog): Promise<QuestionLog> {
    const newQuestion: QuestionLog = {
      id: crypto.randomUUID(),
      userId: question.userId,
      questionText: question.questionText,
      source: question.source || "chat_ui",
      createdAt: new Date(),
    };
    
    this.questionsLog.set(newQuestion.id, newQuestion);
    return newQuestion;
  }
  
  async getTopQuestions(userId: string, days: number, limit: number): Promise<Array<{ questionText: string; count: number }>> {
    const cutoffDate = new Date();
    cutoffDate.setDate(cutoffDate.getDate() - days);
    
    // Filter questions within the time window AND by userId
    const recentQuestions = Array.from(this.questionsLog.values())
      .filter(q => q.createdAt >= cutoffDate && q.userId === userId);
    
    // Group by normalized question text and count, keeping original text
    const questionCounts = new Map<string, { original: string; count: number }>();
    for (const question of recentQuestions) {
      const normalized = question.questionText.toLowerCase().trim();
      const existing = questionCounts.get(normalized);
      if (existing) {
        existing.count++;
      } else {
        questionCounts.set(normalized, { original: question.questionText, count: 1 });
      }
    }
    
    // Convert to array and sort by count (desc)
    const result = Array.from(questionCounts.values())
      .map(({ original, count }) => ({ questionText: original, count }))
      .sort((a, b) => b.count - a.count)
      .slice(0, limit);
    
    return result;
  }
}

export class DatabaseStorage implements IStorage {
  private db: NonNullable<typeof db>;

  constructor() {
    if (!db) {
      throw new Error("Database not available - DatabaseStorage requires a database connection");
    }
    this.db = db;
  }

  // User methods
  async getUser(id: string): Promise<User | undefined> {
    const [user] = await this.db.select().from(users).where(eq(users.id, id));
    return user || undefined;
  }

  async getUserByUsername(username: string): Promise<User | undefined> {
    const [user] = await this.db.select().from(users).where(eq(users.username, username));
    return user || undefined;
  }

  async createUser(insertUser: InsertUser): Promise<User> {
    const [user] = await this.db
      .insert(users)
      .values(insertUser)
      .returning();
    return user;
  }

  // Session methods
  async createSession(session: InsertSession): Promise<Session> {
    const [newSession] = await this.db
      .insert(sessions)
      .values(session)
      .returning();
    return newSession;
  }

  async getSession(id: string): Promise<Session | undefined> {
    const [session] = await this.db
      .select()
      .from(sessions)
      .where(eq(sessions.id, id));
    return session || undefined;
  }

  async deleteSession(id: string): Promise<void> {
    await this.db.delete(sessions).where(eq(sessions.id, id));
  }

  async cleanupExpiredSessions(): Promise<void> {
    await this.db.delete(sessions).where(lt(sessions.expiresAt, new Date()));
  }

  // Conversation methods
  async getConversation(id: string): Promise<Conversation | undefined> {
    const [conversation] = await this.db
      .select()
      .from(conversations)
      .where(eq(conversations.id, id));
    return conversation || undefined;
  }

  async createConversation(conversation: InsertConversation): Promise<Conversation> {
    const [newConversation] = await this.db
      .insert(conversations)
      .values(conversation)
      .returning();
    return newConversation;
  }

  async getUserConversations(userId: string): Promise<Conversation[]> {
    return await this.db
      .select()
      .from(conversations)
      .where(eq(conversations.userId, userId))
      .orderBy(desc(conversations.updatedAt));
  }

  async updateConversationTitle(id: string, title: string): Promise<void> {
    await this.db
      .update(conversations)
      .set({ title, updatedAt: new Date() })
      .where(eq(conversations.id, id));
  }

  // Message methods
  async getConversationMessages(conversationId: string): Promise<Message[]> {
    return await this.db
      .select()
      .from(messages)
      .where(eq(messages.conversationId, conversationId))
      .orderBy(messages.timestamp);
  }

  async addMessage(message: InsertMessage): Promise<Message> {
    const [newMessage] = await this.db
      .insert(messages)
      .values(message)
      .returning();
    
    // Update conversation updatedAt timestamp
    await this.db
      .update(conversations)
      .set({ updatedAt: new Date() })
      .where(eq(conversations.id, message.conversationId));
    
    return newMessage;
  }

  // Legacy conversation history methods (for backward compatibility)
  async getConversationHistory(conversationId: string): Promise<ConversationMessage[]> {
    const msgs = await this.getConversationMessages(conversationId);
    // Return last 10 messages for context window
    return msgs.slice(-10).map(m => ({
      role: m.role as "user" | "assistant",
      content: m.content,
      timestamp: m.timestamp,
    }));
  }

  async addToConversationHistory(conversationId: string, role: "user" | "assistant", content: string): Promise<void> {
    await this.addMessage({
      conversationId,
      role,
      content,
      metadata: null,
    });
  }

  async clearConversationHistory(conversationId: string): Promise<void> {
    await this.db
      .delete(messages)
      .where(eq(messages.conversationId, conversationId));
  }

  // Document methods
  async createDocument(document: InsertDocument): Promise<Document> {
    const [newDocument] = await this.db
      .insert(documents)
      .values(document)
      .returning();
    return newDocument;
  }

  async getUserDocuments(userId: string): Promise<Document[]> {
    return await this.db
      .select()
      .from(documents)
      .where(eq(documents.userId, userId))
      .orderBy(desc(documents.createdAt));
  }

  async getDocument(id: string): Promise<Document | undefined> {
    const [document] = await this.db
      .select()
      .from(documents)
      .where(eq(documents.id, id));
    return document || undefined;
  }

  async updateDocumentStatus(id: string, status: string, chunkCount?: number): Promise<void> {
    const updateData: any = { 
      status,
      processedAt: new Date(),
    };
    if (chunkCount !== undefined) {
      updateData.chunkCount = chunkCount;
    }
    await this.db
      .update(documents)
      .set(updateData)
      .where(eq(documents.id, id));
  }

  async createDocumentChunk(chunk: InsertDocumentChunk): Promise<DocumentChunk> {
    const [newChunk] = await this.db
      .insert(documentChunks)
      .values(chunk)
      .returning();
    return newChunk;
  }

  async createDocumentChunks(chunks: InsertDocumentChunk[]): Promise<DocumentChunk[]> {
    if (chunks.length === 0) return [];
    const newChunks = await this.db
      .insert(documentChunks)
      .values(chunks)
      .returning();
    return newChunks;
  }

  async getDocumentChunks(documentId: string): Promise<DocumentChunk[]> {
    return await this.db
      .select()
      .from(documentChunks)
      .where(eq(documentChunks.documentId, documentId))
      .orderBy(documentChunks.chunkIndex);
  }
  
  // Questions log methods
  async logQuestion(question: InsertQuestionLog): Promise<QuestionLog> {
    const [newQuestion] = await this.db
      .insert(questionsLog)
      .values(question)
      .returning();
    return newQuestion;
  }
  
  async getTopQuestions(userId: string, days: number, limit: number): Promise<Array<{ questionText: string; count: number }>> {
    const cutoffDate = new Date();
    cutoffDate.setDate(cutoffDate.getDate() - days);
    
    // Get recent questions from database filtered by userId
    const recentQuestions = await this.db
      .select()
      .from(questionsLog)
      .where(sql`${questionsLog.createdAt} >= ${cutoffDate} AND ${questionsLog.userId} = ${userId}`);
    
    // Group by normalized question text and count, keeping original text
    const questionCounts = new Map<string, { original: string; count: number }>();
    for (const question of recentQuestions) {
      const normalized = question.questionText.toLowerCase().trim();
      const existing = questionCounts.get(normalized);
      if (existing) {
        existing.count++;
      } else {
        questionCounts.set(normalized, { original: question.questionText, count: 1 });
      }
    }
    
    // Convert to array and sort by count (desc)
    const result = Array.from(questionCounts.values())
      .map(({ original, count }) => ({ questionText: original, count }))
      .sort((a, b) => b.count - a.count)
      .slice(0, limit);
    
    return result;
  }
}

// Initialize storage based on database availability
let storageInstance: IStorage | null = null;

export async function initializeStorage(): Promise<IStorage> {
  if (storageInstance) {
    return storageInstance;
  }
  
  try {
    if (db) {
      storageInstance = new DatabaseStorage();
      console.log("✅ Using DatabaseStorage with PostgreSQL");
    } else {
      storageInstance = new MemStorage();
      console.log("✅ Using MemStorage (in-memory mode)");
    }
  } catch (error) {
    console.error("⚠️ DatabaseStorage failed, falling back to MemStorage:", error);
    storageInstance = new MemStorage();
  }
  
  return storageInstance;
}

function getStorageInstance(): IStorage {
  if (!storageInstance) {
    throw new Error("Storage not initialized - call initializeStorage() first");
  }
  return storageInstance;
}

// Export storage accessor that uses the initialized instance
export const storage: IStorage = new Proxy({} as IStorage, {
  get(target, prop) {
    const instance = getStorageInstance();
    const value = (instance as any)[prop];
    return typeof value === 'function' ? value.bind(instance) : value;
  }
});
