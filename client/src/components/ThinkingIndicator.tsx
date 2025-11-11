import { Bot, Brain } from "lucide-react";

export default function ThinkingIndicator() {
  return (
    <div className="group w-full bg-[#F7F7F8]" data-testid="thinking-indicator">
      <div className="max-w-3xl mx-auto px-4 py-6 flex gap-6">
        <div className="flex-shrink-0">
          <div className="w-8 h-8 rounded-full flex items-center justify-center bg-[#10A37F] text-white">
            <Bot size={18} />
          </div>
        </div>
        <div className="flex-1 min-w-0 pt-1">
          <div className="flex items-center gap-2 text-[#6B6B6B]">
            <Brain size={16} className="animate-pulse" />
            <span className="text-sm font-medium">Thinking...</span>
          </div>
          <div className="mt-2 space-y-1">
            <div className="h-2 bg-[#E5E5E5] rounded-full overflow-hidden">
              <div className="h-full bg-[#10A37F] animate-[progress_2s_ease-in-out_infinite]" style={{ width: '60%' }} />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
