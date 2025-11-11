import { Bot } from "lucide-react";

export default function LoadingIndicator() {
  return (
    <div className="flex gap-4 p-6 bg-white" data-testid="loading-indicator">
      <div className="flex max-w-3xl w-full mx-auto gap-4">
        <div className="flex-shrink-0 w-8 h-8 rounded-sm bg-[#10A37F] text-white flex items-center justify-center">
          <Bot size={20} />
        </div>
        <div className="flex-1 min-w-0 flex items-center">
          <div className="flex gap-1">
            <div
              className="w-2 h-2 bg-[#202123] rounded-full animate-bounce"
              style={{ animationDelay: "0ms", animationDuration: "1s" }}
            />
            <div
              className="w-2 h-2 bg-[#202123] rounded-full animate-bounce"
              style={{ animationDelay: "150ms", animationDuration: "1s" }}
            />
            <div
              className="w-2 h-2 bg-[#202123] rounded-full animate-bounce"
              style={{ animationDelay: "300ms", animationDuration: "1s" }}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
