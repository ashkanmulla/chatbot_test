import { useState, useEffect, useRef } from "react";
import { ChevronDown } from "lucide-react";
import Sidebar from "./Sidebar";
import ChatMessageNew from "./ChatMessageNew";
import ChatInputNew from "./ChatInputNew";
import LoadingIndicatorNew from "./LoadingIndicatorNew";
import EmptyState from "./EmptyState";
import { Button } from "@/components/ui/button";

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
    if (!activeConversationId) {
      createNewConversation();
      setTimeout(() => handleSend(content), 100);
      return;
    }

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content,
    };

    setConversations((prev) =>
      prev.map((conv) =>
        conv.id === activeConversationId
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

    setIsLoading(true);

    // TODO: Replace with actual Ollama API call
    setTimeout(() => {
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content:
          "I'm a demo interface. In the full version, I'll be powered by Ollama running locally with FAISS vector database for intelligent, context-aware responses based on your documents and data.",
      };

      setConversations((prev) =>
        prev.map((conv) =>
          conv.id === activeConversationId
            ? {
                ...conv,
                messages: [...conv.messages, aiMessage],
                updatedAt: new Date(),
              }
            : conv
        )
      );
      setIsLoading(false);
    }, 1500);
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
            <Button
              variant="ghost"
              className="text-[#2F2F2F] hover:bg-[#F5F5F5] gap-1"
              data-testid="button-model-select"
            >
              <span className="font-medium">ChatGPT 5</span>
              <ChevronDown size={16} />
            </Button>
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
              {isLoading && <LoadingIndicatorNew />}
              <div ref={messagesEndRef} />
            </>
          )}
        </div>

        <ChatInputNew onSend={handleSend} disabled={isLoading} />
      </div>
    </div>
  );
}
