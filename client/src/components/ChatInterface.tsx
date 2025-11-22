import { useState, useEffect, useRef } from "react";
import { useLocation } from "wouter";
import { LogOut, Search } from "lucide-react";
import Sidebar from "./Sidebar";
import ChatMessageNew from "./ChatMessageNew";
import ChatInputNew from "./ChatInputNew";
import LoadingIndicatorNew from "./LoadingIndicatorNew";
import ThinkingIndicator from "./ThinkingIndicator";
import EmptyState from "./EmptyState";
import ModelSelector, { ollamaModels } from "./ModelSelector";
import { ThemeToggle } from "./ThemeToggle";
import { Button } from "@/components/ui/button";
import { logout, getUsername } from "@/lib/auth";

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
  const [, setLocation] = useLocation();
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isThinking, setIsThinking] = useState(false);
  const [reasoningSteps, setReasoningSteps] = useState<string[]>([]);
  const [isSidebarOpen, setIsSidebarOpen] = useState(() => {
    // Start with sidebar closed on mobile, open on desktop
    return window.innerWidth >= 768;
  });
  const [selectedModel, setSelectedModel] = useState(() => {
    return localStorage.getItem("selected-ollama-model") || "llama3.2";
  });
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const handleLogout = () => {
    logout();
    setLocation("/login");
  };

  const activeConversation = conversations.find((c) => c.id === activeConversationId);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [activeConversation?.messages, isLoading]);

  const createNewConversation = async () => {
    try {
      const sessionId = sessionStorage.getItem("sessionId");
      const response = await fetch("/api/conversations", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Session-Id": sessionId || "",
        },
        body: JSON.stringify({
          model: selectedModel,
        }),
      });

      if (!response.ok) {
        console.error("Failed to create conversation");
        return;
      }

      const backendConv = await response.json();
      const newConv: Conversation = {
        id: backendConv.id,
        title: backendConv.title || "New conversation",
        messages: [],
        updatedAt: new Date(backendConv.updatedAt),
      };
      setConversations((prev) => [newConv, ...prev]);
      setActiveConversationId(newConv.id);
    } catch (error) {
      console.error("Error creating conversation:", error);
    }
  };

  const handleSend = async (content: string, useWebSearch = false) => {
    let convId = activeConversationId;
    
    // Create conversation in backend if none exists
    if (!convId) {
      try {
        const sessionId = sessionStorage.getItem("sessionId");
        const response = await fetch("/api/conversations", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-Session-Id": sessionId || "",
          },
          body: JSON.stringify({
            model: selectedModel,
          }),
        });

        if (response.ok) {
          const backendConv = await response.json();
          convId = backendConv.id;
          const newConv: Conversation = {
            id: backendConv.id,
            title: backendConv.title || content.slice(0, 30),
            messages: [],
            updatedAt: new Date(backendConv.updatedAt),
          };
          setConversations((prev) => [newConv, ...prev]);
          setActiveConversationId(convId);
        }
      } catch (error) {
        console.error("Failed to create conversation:", error);
        return;
      }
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
    setReasoningSteps([]);

    try {
      const sessionId = sessionStorage.getItem("sessionId");
      
      // Call backend API with streaming
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Session-Id": sessionId || "",
        },
        body: JSON.stringify({
          message: content,
          conversationId: convId,
          model: selectedModel,
          useWebSearch, // Pass web search flag to backend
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
                
                if (data.reasoning) {
                  // Preserve full structured event data for ThinkingIndicator
                  const reasoningText = typeof data.reasoning === 'string' 
                    ? data.reasoning 
                    : JSON.stringify(data);
                  
                  setReasoningSteps((prev) => [...prev, reasoningText]);
                  setIsThinking(true);
                  continue;
                }

                if (data.chunk) {
                  setIsThinking(false);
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
          "Ollama connection failed. To enable AI responses:\n\n1. Install Ollama from https://ollama.ai\n2. Run: ollama serve\n3. Pull a model: ollama pull llama3.2\n4. Restart this application\n\nSee README.md for detailed setup instructions.",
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
    <div className="flex h-screen bg-background overflow-hidden">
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
        {/* Global Header - Mobile-Responsive */}
        <header className="border-b border-border bg-background">
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-10 py-2.5">
            <div className="flex items-center justify-between gap-2">
            {/* Left: CEO Chatbot Branding + Model Info */}
            <div className="flex items-center gap-2 min-w-0">
              <div className="min-w-0 flex items-center gap-2">
                <h1 className="text-base md:text-lg font-semibold text-foreground">CEO Chatbot</h1>
                <div className="flex items-center gap-1 md:gap-2">
                  <span className="hidden md:inline text-xs text-muted-foreground">
                    Using: {ollamaModels.find(m => m.id === selectedModel)?.name || selectedModel}
                  </span>
                  <ModelSelector selectedModel={selectedModel} onModelChange={setSelectedModel} />
                </div>
              </div>
            </div>

            {/* Middle: Status Indicators - Hidden on mobile */}
            <div className="hidden md:flex items-center gap-2">
              {isThinking && reasoningSteps.length > 0 && (
                <div className="flex items-center gap-1 px-2 py-1 bg-muted rounded text-xs text-primary">
                  <div className="w-2 h-2 bg-primary rounded-full animate-pulse"></div>
                  <span>Reasoning active</span>
                </div>
              )}
              {reasoningSteps.some(step => step.includes("Searching web")) && (
                <div className="flex items-center gap-1 px-2 py-1 bg-muted rounded text-xs text-primary">
                  <Search className="w-3 h-3" />
                  <span>Web search enabled</span>
                </div>
              )}
            </div>

            {/* Right: Account Controls */}
            <div className="flex items-center gap-2 md:gap-3">
              <span className="hidden sm:inline-block text-sm font-medium text-foreground truncate max-w-[120px]" data-testid="text-header-username">
                Welcome Shaista
              </span>
              <ThemeToggle />
              <Button
                variant="ghost"
                size="sm"
                onClick={handleLogout}
                data-testid="button-logout"
              >
                <LogOut size={16} />
              </Button>
            </div>
          </div>
        </div>
        </header>

        <div className="flex-1 overflow-y-auto" data-testid="container-messages">
          {!activeConversation || activeConversation.messages.length === 0 ? (
            <EmptyState onQuestionClick={(question) => handleSend(question, false)} />
          ) : (
            <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-10">
              {activeConversation.messages.map((message) => (
                <ChatMessageNew key={message.id} role={message.role} content={message.content} />
              ))}
              {isThinking && <ThinkingIndicator reasoningSteps={reasoningSteps} />}
              {isLoading && !isThinking && <LoadingIndicatorNew />}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        <ChatInputNew onSend={handleSend} disabled={isLoading} />
      </div>
    </div>
  );
}
