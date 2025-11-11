import { Brain } from "lucide-react";

interface ThinkingIndicatorProps {
  reasoningSteps?: string[];
}

export default function ThinkingIndicator({ reasoningSteps = [] }: ThinkingIndicatorProps) {
  return (
    <div className="group w-full bg-[#F7F7F8]" data-testid="thinking-indicator">
      <div className="max-w-3xl mx-auto px-4 py-6">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-sm font-semibold text-[#2F2F2F]">ChatGPT</span>
          </div>
          <div className="flex items-center gap-2 text-[#6B6B6B] mb-3">
            <Brain size={16} className="animate-pulse" />
            <span className="text-sm font-medium">Thinking...</span>
          </div>
          {reasoningSteps.length > 0 && (
            <div className="space-y-2 mb-3">
              {reasoningSteps.map((step, index) => (
                <div key={index} className="text-sm text-[#6B6B6B] flex items-start gap-2">
                  <span className="text-[#10A37F]">→</span>
                  <span>{step}</span>
                </div>
              ))}
            </div>
          )}
          <div className="space-y-1">
            <div className="h-2 bg-[#E5E5E5] rounded-full overflow-hidden">
              <div className="h-full bg-[#10A37F] animate-[progress_2s_ease-in-out_infinite]" style={{ width: '60%' }} />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
