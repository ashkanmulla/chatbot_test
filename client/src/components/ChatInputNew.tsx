import { useState } from "react";
import { ArrowUp } from "lucide-react";
import { Button } from "@/components/ui/button";

export interface ChatInputNewProps {
  onSend: (message: string) => void;
  disabled?: boolean;
  placeholder?: string;
}

export default function ChatInputNew({
  onSend,
  disabled = false,
  placeholder = "Message ChatGPT",
}: ChatInputNewProps) {
  const [input, setInput] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (input.trim() && !disabled) {
      onSend(input.trim());
      setInput("");
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="w-full border-t border-transparent bg-white">
      <div className="max-w-3xl mx-auto px-4 py-4">
        <form onSubmit={handleSubmit} className="relative">
          <div className="relative flex items-center bg-[#F4F4F4] rounded-3xl border border-[#E5E5E5] focus-within:border-[#10A37F] transition-colors">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={placeholder}
              disabled={disabled}
              rows={1}
              className="flex-1 bg-transparent px-4 py-3 pr-12 text-base resize-none outline-none placeholder:text-[#8E8E8E] max-h-52"
              style={{
                minHeight: "44px",
                maxHeight: "200px",
              }}
              onInput={(e) => {
                const target = e.target as HTMLTextAreaElement;
                target.style.height = "44px";
                target.style.height = Math.min(target.scrollHeight, 200) + "px";
              }}
              data-testid="input-message"
            />
            <Button
              type="submit"
              size="icon"
              disabled={!input.trim() || disabled}
              className="absolute right-2 h-8 w-8 rounded-full bg-[#10A37F] hover:bg-[#0e8f6f] text-white disabled:opacity-30 disabled:bg-[#D7D7D7]"
              data-testid="button-send"
            >
              <ArrowUp size={18} />
            </Button>
          </div>
        </form>
        <p className="text-xs text-center text-[#666] mt-2">
          ChatGPT can make mistakes. Check important info.
        </p>
      </div>
    </div>
  );
}
