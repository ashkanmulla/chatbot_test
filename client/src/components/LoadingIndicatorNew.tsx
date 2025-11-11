import { Bot } from "lucide-react";

export default function LoadingIndicatorNew() {
  return (
    <div className="group w-full bg-[#F7F7F8]" data-testid="loading-indicator">
      <div className="max-w-3xl mx-auto px-4 py-6 flex gap-6">
        <div className="flex-shrink-0">
          <div className="w-8 h-8 rounded-full flex items-center justify-center bg-[#10A37F] text-white">
            <Bot size={18} />
          </div>
        </div>
        <div className="flex-1 min-w-0 pt-1">
          <div className="flex gap-1">
            <div
              className="w-2 h-2 bg-[#8E8E8E] rounded-full animate-bounce"
              style={{ animationDelay: "0ms", animationDuration: "1s" }}
            />
            <div
              className="w-2 h-2 bg-[#8E8E8E] rounded-full animate-bounce"
              style={{ animationDelay: "150ms", animationDuration: "1s" }}
            />
            <div
              className="w-2 h-2 bg-[#8E8E8E] rounded-full animate-bounce"
              style={{ animationDelay: "300ms", animationDuration: "1s" }}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
