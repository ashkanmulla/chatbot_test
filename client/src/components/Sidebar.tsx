import { useState } from "react";
import { PanelLeft, SquarePen, Search, Folder } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import logoImage from "@assets/download_1762935821162.jpg";

export interface Conversation {
  id: string;
  title: string;
  updatedAt: Date;
}

export interface SidebarProps {
  conversations: Conversation[];
  activeConversationId: string | null;
  onSelectConversation: (id: string) => void;
  onNewChat: () => void;
  onDeleteConversation: (id: string) => void;
  isOpen: boolean;
  onToggle: () => void;
}

export default function Sidebar({
  conversations,
  activeConversationId,
  onSelectConversation,
  onNewChat,
  isOpen,
  onToggle,
}: SidebarProps) {
  const [searchQuery, setSearchQuery] = useState("");

  const filteredConversations = conversations.filter((conv) =>
    conv.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <>
      {/* Show hamburger when sidebar is closed (mobile AND desktop) */}
      {!isOpen && (
        <Button
          variant="ghost"
          size="icon"
          onClick={onToggle}
          className="absolute top-3 left-3 z-50"
          data-testid="button-toggle-sidebar"
        >
          <PanelLeft size={20} />
        </Button>
      )}

      {/* Mobile overlay when sidebar is open */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40 md:hidden"
          onClick={onToggle}
          data-testid="sidebar-overlay"
        />
      )}

      {/* Sidebar - responsive */}
      <div
        className={`${
          isOpen ? "translate-x-0" : "-translate-x-full md:translate-x-0"
        } ${
          isOpen ? "w-64" : "w-0"
        } fixed md:relative inset-y-0 left-0 z-50 bg-sidebar border-r border-sidebar-border transition-all duration-300 flex flex-col overflow-hidden`}
        data-testid="sidebar"
      >
        <div className="p-2 space-y-1">
          <div className="flex items-center justify-between px-2 py-1">
            <div className="flex items-center gap-2">
              <img src={logoImage} alt="CEO Chatbot" className="w-8 h-8 rounded-lg" />
              <span className="text-lg font-semibold text-sidebar-foreground">CEO Chatbot</span>
            </div>
            <Button
              variant="ghost"
              size="icon"
              onClick={onToggle}
              data-testid="button-close-sidebar"
            >
              <PanelLeft size={20} />
            </Button>
          </div>

          <Button
            variant="ghost"
            onClick={onNewChat}
            className="w-full justify-start"
            data-testid="button-new-chat"
          >
            <SquarePen size={18} className="mr-2" />
            <span>New chat</span>
          </Button>

          <Button variant="ghost" className="w-full justify-start">
            <Search size={18} className="mr-2" />
            <span>Search chats</span>
          </Button>
        </div>

        <div className="px-4 py-2 mt-2 border-t border-sidebar-border">
          <p className="text-xs font-medium text-muted-foreground uppercase tracking-wide">Recent</p>
        </div>

        <ScrollArea className="flex-1 px-2">
          <div className="space-y-1 pb-2">
            {filteredConversations.length === 0 ? (
              <p className="text-xs text-muted-foreground text-center py-4">
                {searchQuery ? "No results" : "No conversations yet"}
              </p>
            ) : (
              filteredConversations.map((conv) => (
                <Button
                  key={conv.id}
                  variant="ghost"
                  onClick={() => onSelectConversation(conv.id)}
                  className={`w-full justify-start ${
                    activeConversationId === conv.id ? "bg-sidebar-accent" : ""
                  }`}
                  data-testid={`conversation-${conv.id}`}
                >
                  <Folder size={16} className="mr-2 flex-shrink-0" />
                  <span className="flex-1 truncate text-left">{conv.title}</span>
                </Button>
              ))
            )}
          </div>
        </ScrollArea>

        <div className="p-2 border-t border-sidebar-border">
          <Button variant="ghost" className="w-full justify-start">
            <div className="w-6 h-6 rounded-full bg-primary flex items-center justify-center text-primary-foreground text-xs mr-2">
              A
            </div>
            <span>Askan Mulla</span>
          </Button>
        </div>
      </div>
    </>
  );
}
