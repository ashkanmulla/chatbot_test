import { useState } from "react";
import { Plus, Mic, Paperclip } from "lucide-react";
import { Button } from "@/components/ui/button";

export interface ChatInputNewProps {
  onSend: (message: string) => void;
  disabled?: boolean;
  placeholder?: string;
}

export default function ChatInputNew({
  onSend,
  disabled = false,
  placeholder = "Ask anything",
}: ChatInputNewProps) {
  const [input, setInput] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (input.trim() && !disabled) {
      onSend(input.trim());
      setInput("");
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="w-full bg-white pb-6">
      <div className="max-w-3xl mx-auto px-4">
        <form onSubmit={handleSubmit} className="relative">
          <div className="relative flex items-center gap-2 bg-white rounded-full border border-[#D1D1D1] shadow-sm px-4 py-2.5 focus-within:border-[#10A37F] transition-colors">
            <Button
              type="button"
              size="icon"
              variant="ghost"
              className="h-8 w-8 rounded-full text-[#6B6B6B] hover:bg-[#F5F5F5]"
            >
              <Plus size={20} />
            </Button>
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={placeholder}
              disabled={disabled}
              className="flex-1 bg-transparent text-base outline-none placeholder:text-[#8E8E8E]"
              data-testid="input-message"
            />
            <Button
              type="button"
              size="icon"
              variant="ghost"
              className="h-8 w-8 rounded-full text-[#6B6B6B] hover:bg-[#F5F5F5]"
            >
              <Mic size={20} />
            </Button>
            <Button
              type="submit"
              size="icon"
              disabled={!input.trim() || disabled}
              className="h-8 w-8 rounded-full bg-black hover:bg-black/90 text-white disabled:opacity-30 disabled:bg-[#D7D7D7]"
              data-testid="button-send"
            >
              <Paperclip size={18} />
            </Button>
          </div>
        </form>
        <p className="text-xs text-center text-[#8E8E8E] mt-2">
          ChatGPT can make mistakes. Check important info.
        </p>
      </div>
    </div>
  );
}
