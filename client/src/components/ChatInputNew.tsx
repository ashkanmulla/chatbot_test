import { useState, useRef } from "react";
import { Plus, Mic, Upload, Globe, Send, Search, Image, Bot, Share2, MoreHorizontal, GraduationCap, Palette, Check } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useToast } from "@/hooks/use-toast";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
  DropdownMenuSeparator,
  DropdownMenuSub,
  DropdownMenuSubContent,
  DropdownMenuSubTrigger,
} from "@/components/ui/dropdown-menu";

export interface ChatInputNewProps {
  onSend: (message: string, useWebSearch?: boolean) => void;
  disabled?: boolean;
  placeholder?: string;
}

export default function ChatInputNew({
  onSend,
  disabled = false,
  placeholder = "Ask anything",
}: ChatInputNewProps) {
  const [input, setInput] = useState("");
  const [useWebSearch, setUseWebSearch] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { toast } = useToast();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (input.trim() && !disabled) {
      onSend(input.trim(), useWebSearch);
      setInput("");
      setUseWebSearch(false); // Reset web search toggle after sending
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (!files || files.length === 0) return;

    const file = files[0];
    
    // Check file type
    const allowedTypes = ['text/plain', 'application/pdf', 'text/markdown', 'text/csv'];
    if (!allowedTypes.includes(file.type) && !file.name.endsWith('.txt') && !file.name.endsWith('.md')) {
      toast({
        title: "Unsupported file type",
        description: "Please upload .txt, .pdf, .md, or .csv files",
        variant: "destructive",
      });
      return;
    }

    // Check file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
      toast({
        title: "File too large",
        description: "Maximum file size is 10MB",
        variant: "destructive",
      });
      return;
    }

    try {
      const text = await file.text();
      const sessionId = sessionStorage.getItem("sessionId");
      
      // Upload to backend with authentication
      const response = await fetch("/api/documents/upload", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Session-Id": sessionId || "",
        },
        body: JSON.stringify({
          documents: [text],
          filename: file.name,
        }),
      });

      if (response.ok) {
        toast({
          title: "File uploaded successfully",
          description: `${file.name} has been added to the knowledge base`,
        });
        setInput(`I've uploaded "${file.name}". What would you like to know about it?`);
      } else {
        throw new Error("Upload failed");
      }
    } catch (error) {
      toast({
        title: "Upload failed",
        description: "Failed to upload file. Please try again.",
        variant: "destructive",
      });
    }

    // Reset file input
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  };

  return (
    <div className="w-full bg-background pb-3 md:pb-4 px-3 md:px-0">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-10">
        <form onSubmit={handleSubmit} className="relative">
          <input
            ref={fileInputRef}
            type="file"
            className="hidden"
            accept=".txt,.pdf,.md,.csv,text/plain,application/pdf,text/markdown,text/csv"
            onChange={handleFileUpload}
            data-testid="file-input"
          />
          <div className="relative flex items-center gap-1.5 md:gap-2 bg-background rounded-full border border-border shadow-sm px-3 md:px-4 py-2 sm:py-2.5 lg:py-3 focus-within:border-primary transition-colors">
            {!disabled && (
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button
                    type="button"
                    size="icon"
                    variant="ghost"
                    className="h-8 w-8 rounded-full"
                    data-testid="button-menu"
                  >
                    <Plus size={20} />
                  </Button>
                </DropdownMenuTrigger>
              <DropdownMenuContent align="start" className="w-52">
                <DropdownMenuItem
                  onClick={() => fileInputRef.current?.click()}
                  className="flex items-center gap-2.5 cursor-pointer py-2"
                  data-testid="menu-upload"
                >
                  <Upload size={16} />
                  <span className="text-sm">Add photos & files</span>
                </DropdownMenuItem>
                <DropdownMenuItem
                  className="flex items-center gap-2.5 cursor-pointer py-2"
                  data-testid="menu-deep-research"
                >
                  <Search size={16} />
                  <span className="text-sm">Deep research</span>
                </DropdownMenuItem>
                <DropdownMenuItem
                  className="flex items-center gap-2.5 cursor-pointer py-2"
                  data-testid="menu-create-image"
                >
                  <Image size={16} />
                  <span className="text-sm">Create image</span>
                </DropdownMenuItem>
                <DropdownMenuItem
                  className="flex items-center gap-2.5 cursor-pointer py-2"
                  data-testid="menu-agent-mode"
                >
                  <Bot size={16} />
                  <span className="text-sm">Agent mode</span>
                </DropdownMenuItem>
                <DropdownMenuItem
                  className="flex items-center gap-2.5 cursor-pointer py-2"
                  data-testid="menu-add-sources"
                >
                  <Share2 size={16} />
                  <span className="text-sm">Add sources</span>
                </DropdownMenuItem>
                
                <DropdownMenuSeparator />
                
                <DropdownMenuSub>
                  <DropdownMenuSubTrigger className="flex items-center gap-2.5 cursor-pointer py-2">
                    <MoreHorizontal size={18} />
                    <span>More</span>
                  </DropdownMenuSubTrigger>
                  <DropdownMenuSubContent className="w-48">
                    <DropdownMenuItem
                      className="flex items-center gap-3 cursor-pointer py-2"
                      data-testid="menu-study-learn"
                    >
                      <GraduationCap size={16} />
                      <span>Study and learn</span>
                    </DropdownMenuItem>
                    <DropdownMenuItem
                      onClick={() => {
                        setUseWebSearch(!useWebSearch);
                        toast({
                          title: useWebSearch ? "Web Search Disabled" : "Web Search Enabled",
                          description: useWebSearch 
                            ? "Next message will use local knowledge only" 
                            : "Next message will search the web for current information",
                        });
                      }}
                      className="flex items-center gap-3 cursor-pointer py-2"
                      data-testid="menu-websearch"
                    >
                      <Globe size={16} className={useWebSearch ? "text-primary" : ""} />
                      <span className={`flex-1 ${useWebSearch ? "text-primary font-medium" : ""}`}>
                        Web search
                      </span>
                      {useWebSearch && <Check size={16} className="text-primary" />}
                    </DropdownMenuItem>
                    <DropdownMenuItem
                      className="flex items-center gap-3 cursor-pointer py-2"
                      data-testid="menu-canvas"
                    >
                      <Palette size={16} />
                      <span>Canvas</span>
                    </DropdownMenuItem>
                  </DropdownMenuSubContent>
                </DropdownMenuSub>
              </DropdownMenuContent>
            </DropdownMenu>
            )}
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={useWebSearch ? "Search the web..." : placeholder}
              disabled={disabled}
              className="flex-1 bg-transparent text-sm md:text-base outline-none placeholder:text-muted-foreground"
              data-testid="input-message"
            />
            <Button
              type="button"
              size="icon"
              variant="ghost"
              className="h-8 w-8 md:h-9 md:w-9 rounded-full touch-manipulation"
              data-testid="button-mic"
            >
              <Mic size={18} className="md:w-5 md:h-5" />
            </Button>
            <Button
              type="submit"
              size="icon"
              disabled={!input.trim() || disabled}
              className="h-8 w-8 md:h-9 md:w-9 rounded-full bg-foreground hover:bg-foreground/90 text-background disabled:opacity-30 touch-manipulation"
              data-testid="button-send"
            >
              <Send size={16} className="md:w-[18px] md:h-[18px]" />
            </Button>
          </div>
        </form>
        <p className="text-xs text-center text-muted-foreground mt-1.5 md:mt-2 px-2">
          CEO Chatbot can make mistakes. Check important info.
        </p>
      </div>
    </div>
  );
}
