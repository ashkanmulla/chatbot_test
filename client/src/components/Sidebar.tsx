import { useState } from "react";
import { PanelLeft, SquarePen, Search, BookOpen, Code2, Compass, Folder, User } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Input } from "@/components/ui/input";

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
      {!isOpen && (
        <Button
          variant="ghost"
          size="icon"
          onClick={onToggle}
          className="absolute top-3 left-3 z-50 text-[#6B6B6B] hover:bg-[#F5F5F5]"
          data-testid="button-toggle-sidebar"
        >
          <PanelLeft size={20} />
        </Button>
      )}

      <div
        className={`${
          isOpen ? "w-64" : "w-0"
        } bg-[#F9F9F9] border-r border-[#ECECEC] transition-all duration-300 flex flex-col overflow-hidden`}
        data-testid="sidebar"
      >
        <div className="p-2 space-y-1">
          <div className="flex items-center justify-between px-2 py-1">
            <Button
              variant="ghost"
              size="icon"
              onClick={onToggle}
              className="text-[#6B6B6B] hover:bg-[#ECECEC]"
              data-testid="button-close-sidebar"
            >
              <PanelLeft size={20} />
            </Button>
          </div>

          <button
            onClick={onNewChat}
            className="w-full flex items-center gap-2 px-3 py-2 text-sm text-[#2F2F2F] hover:bg-[#ECECEC] rounded-lg transition-colors"
            data-testid="button-new-chat"
          >
            <SquarePen size={18} />
            <span>New chat</span>
          </button>

          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-[#8E8E8E]" size={16} />
            <Input
              placeholder="Search chats"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-9 bg-white border-[#ECECEC] text-sm h-9"
              data-testid="input-search"
            />
          </div>

          <button className="w-full flex items-center gap-2 px-3 py-2 text-sm text-[#2F2F2F] hover:bg-[#ECECEC] rounded-lg transition-colors">
            <BookOpen size={18} />
            <span>Library</span>
          </button>

          <button className="w-full flex items-center gap-2 px-3 py-2 text-sm text-[#2F2F2F] hover:bg-[#ECECEC] rounded-lg transition-colors">
            <Code2 size={18} />
            <span>Codex</span>
          </button>
        </div>

        <div className="px-4 py-2">
          <p className="text-xs font-medium text-[#8E8E8E] uppercase tracking-wide">GPTs</p>
        </div>

        <div className="px-2 space-y-1">
          <button className="w-full flex items-center gap-2 px-3 py-2 text-sm text-[#2F2F2F] hover:bg-[#ECECEC] rounded-lg transition-colors">
            <Compass size={18} />
            <span>Explore</span>
          </button>
        </div>

        <div className="px-4 py-2 mt-2">
          <p className="text-xs font-medium text-[#8E8E8E] uppercase tracking-wide">Projects</p>
        </div>

        <ScrollArea className="flex-1 px-2">
          <div className="space-y-1 pb-2">
            {filteredConversations.length === 0 ? (
              <p className="text-xs text-[#8E8E8E] text-center py-4">
                {searchQuery ? "No results" : "No conversations yet"}
              </p>
            ) : (
              filteredConversations.map((conv) => (
                <button
                  key={conv.id}
                  onClick={() => onSelectConversation(conv.id)}
                  className={`w-full text-left px-3 py-2 rounded-lg text-sm transition-colors group ${
                    activeConversationId === conv.id
                      ? "bg-[#ECECEC]"
                      : "hover:bg-[#ECECEC]"
                  }`}
                  data-testid={`conversation-${conv.id}`}
                >
                  <div className="flex items-center gap-2 text-[#2F2F2F]">
                    <Folder size={16} className="flex-shrink-0" />
                    <span className="flex-1 truncate">{conv.title}</span>
                  </div>
                </button>
              ))
            )}
          </div>
        </ScrollArea>

        <div className="p-2 border-t border-[#ECECEC]">
          <button className="w-full flex items-center gap-2 px-3 py-2 text-sm text-[#2F2F2F] hover:bg-[#ECECEC] rounded-lg transition-colors">
            <div className="w-6 h-6 rounded-full bg-[#10A37F] flex items-center justify-center text-white text-xs">
              A
            </div>
            <span>Askan Mulla</span>
          </button>
        </div>
      </div>
    </>
  );
}
