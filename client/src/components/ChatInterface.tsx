import { useState, useEffect, useRef } from "react";
import Sidebar from "./Sidebar";
import ChatMessageNew from "./ChatMessageNew";
import ChatInputNew from "./ChatInputNew";
import LoadingIndicatorNew from "./LoadingIndicatorNew";
import ThinkingIndicator from "./ThinkingIndicator";
import EmptyState from "./EmptyState";
import ModelSelector from "./ModelSelector";

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
}

export interface Conversation {
  id: string;
  title: string;
  messages: Message[];
  updatedAt: Date;
}

export default function ChatInterface() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isThinking, setIsThinking] = useState(false);
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const activeConversation = conversations.find((c) => c.id === activeConversationId);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [activeConversation?.messages, isLoading]);

  const createNewConversation = () => {
    const newConv: Conversation = {
      id: Date.now().toString(),
      title: "New conversation",
      messages: [],
      updatedAt: new Date(),
    };
    setConversations((prev) => [newConv, ...prev]);
    setActiveConversationId(newConv.id);
  };

  const handleSend = async (content: string) => {
    let convId = activeConversationId;
    
    if (!convId) {
      const newConv: Conversation = {
        id: Date.now().toString(),
        title: "New conversation",
        messages: [],
        updatedAt: new Date(),
      };
      setConversations((prev) => [newConv, ...prev]);
      setActiveConversationId(newConv.id);
      convId = newConv.id;
    }

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content,
    };

    setConversations((prev) =>
      prev.map((conv) =>
        conv.id === convId
          ? {
              ...conv,
              messages: [...conv.messages, userMessage],
              title:
                conv.messages.length === 0
                  ? content.slice(0, 30) + (content.length > 30 ? "..." : "")
                  : conv.title,
              updatedAt: new Date(),
            }
          : conv
      )
    );

    setIsThinking(true);
    setIsLoading(true);

    // Show thinking for 1 second before response
    setTimeout(() => setIsThinking(false), 1000);

    try {
      // Call backend API with streaming
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: content,
          conversationId: convId,
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to get response");
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();
      let aiResponseContent = "";

      if (reader) {
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          const chunk = decoder.decode(value);
          const lines = chunk.split("\n");

          for (const line of lines) {
            if (line.startsWith("data: ")) {
              try {
                const data = JSON.parse(line.slice(6));
                if (data.chunk) {
                  aiResponseContent += data.chunk;
                  
                  // Update AI message in real-time
                  setConversations((prev) =>
                    prev.map((conv) => {
                      if (conv.id === convId) {
                        const existingAiMessage = conv.messages.find(
                          (m) => m.role === "assistant" && m.id === "temp-ai"
                        );
                        
                        if (existingAiMessage) {
                          return {
                            ...conv,
                            messages: conv.messages.map((m) =>
                              m.id === "temp-ai"
                                ? { ...m, content: aiResponseContent }
                                : m
                            ),
                          };
                        } else {
                          return {
                            ...conv,
                            messages: [
                              ...conv.messages,
                              {
                                id: "temp-ai",
                                role: "assistant",
                                content: aiResponseContent,
                              },
                            ],
                          };
                        }
                      }
                      return conv;
                    })
                  );
                }

                if (data.done) {
                  // Finalize message with real ID
                  setConversations((prev) =>
                    prev.map((conv) =>
                      conv.id === convId
                        ? {
                            ...conv,
                            messages: conv.messages.map((m) =>
                              m.id === "temp-ai"
                                ? { ...m, id: Date.now().toString() }
                                : m
                            ),
                            updatedAt: new Date(),
                          }
                        : conv
                    )
                  );
                  setIsLoading(false);
                }
              } catch (e) {
                console.error("Error parsing SSE data:", e);
              }
            }
          }
        }
      }
    } catch (error) {
      console.error("Chat error:", error);
      
      // Fallback to demo response if backend fails
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content:
          "⚠️ Ollama connection failed. To enable AI responses:\n\n1. Install Ollama from https://ollama.ai\n2. Run: ollama serve\n3. Pull a model: ollama pull llama3.2\n4. Restart this application\n\nSee README.md for detailed setup instructions.",
      };

      setConversations((prev) =>
        prev.map((conv) =>
          conv.id === convId
            ? {
                ...conv,
                messages: [...conv.messages, aiMessage],
                updatedAt: new Date(),
              }
            : conv
        )
      );
      setIsLoading(false);
    }
  };

  const handleDeleteConversation = (id: string) => {
    setConversations((prev) => prev.filter((c) => c.id !== id));
    if (activeConversationId === id) {
      setActiveConversationId(null);
    }
  };

  return (
    <div className="flex h-screen bg-white overflow-hidden">
      <Sidebar
        conversations={conversations}
        activeConversationId={activeConversationId}
        onSelectConversation={setActiveConversationId}
        onNewChat={createNewConversation}
        onDeleteConversation={handleDeleteConversation}
        isOpen={isSidebarOpen}
        onToggle={() => setIsSidebarOpen(!isSidebarOpen)}
      />

      <div className="flex-1 flex flex-col overflow-hidden">
        {activeConversation && activeConversation.messages.length > 0 && (
          <header className="border-b border-[#ECECEC] px-4 py-3">
            <ModelSelector />
          </header>
        )}

        <div className="flex-1 overflow-y-auto" data-testid="container-messages">
          {!activeConversation || activeConversation.messages.length === 0 ? (
            <EmptyState />
          ) : (
            <>
              {activeConversation.messages.map((message) => (
                <ChatMessageNew key={message.id} role={message.role} content={message.content} />
              ))}
              {isThinking && <ThinkingIndicator />}
              {isLoading && !isThinking && <LoadingIndicatorNew />}
              <div ref={messagesEndRef} />
            </>
          )}
        </div>

        <ChatInputNew onSend={handleSend} disabled={isLoading} />
      </div>
    </div>
  );
}
