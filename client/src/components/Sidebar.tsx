import { useState } from "react";
import { PanelLeft, SquarePen, Search, Folder, ChevronDown, ChevronRight, Plus, GraduationCap } from "lucide-react";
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
  const [projectsExpanded, setProjectsExpanded] = useState(true);
  
  // Default projects (can be loaded from backend later)
  const projects = [
    { id: "1", name: "purecs", icon: Folder },
    { id: "2", name: "Homework", icon: GraduationCap },
    { id: "3", name: "Knowledge Graph Learning", icon: GraduationCap },
  ];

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
          className="absolute top-3 left-3 z-50"
          data-testid="button-toggle-sidebar"
        >
          <PanelLeft size={20} />
        </Button>
      )}

      <div
        className={`${
          isOpen ? "w-64" : "w-0"
        } bg-sidebar border-r border-sidebar-border transition-all duration-300 flex flex-col overflow-hidden`}
        data-testid="sidebar"
      >
        <div className="p-2 space-y-1">
          <div className="flex items-center justify-between px-2 py-1">
            <div className="flex items-center gap-2">
              <img src={logoImage} alt="PureCSGPT" className="w-8 h-8 rounded-lg" />
              <span className="text-lg font-semibold text-sidebar-foreground">PureCSGPT</span>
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

        {/* Projects Section */}
        <div className="px-2 py-2 mt-2 border-t border-sidebar-border">
          <Button
            variant="ghost"
            onClick={() => setProjectsExpanded(!projectsExpanded)}
            className="w-full justify-start text-xs font-medium text-muted-foreground hover:text-foreground"
            data-testid="button-toggle-projects"
          >
            {projectsExpanded ? (
              <ChevronDown size={14} className="mr-1" />
            ) : (
              <ChevronRight size={14} className="mr-1" />
            )}
            <span>Projects</span>
          </Button>
          
          {projectsExpanded && (
            <div className="mt-1 space-y-1">
              <Button
                variant="ghost"
                className="w-full justify-start text-sm pl-6"
                data-testid="button-new-project"
              >
                <Plus size={16} className="mr-2" />
                <span>New project</span>
              </Button>
              
              {projects.map((project) => {
                const ProjectIcon = project.icon;
                return (
                  <Button
                    key={project.id}
                    variant="ghost"
                    className="w-full justify-start text-sm pl-6"
                    data-testid={`project-${project.id}`}
                  >
                    <ProjectIcon size={16} className="mr-2" />
                    <span className="truncate">{project.name}</span>
                  </Button>
                );
              })}
            </div>
          )}
        </div>

        <div className="px-4 py-2 mt-2">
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
