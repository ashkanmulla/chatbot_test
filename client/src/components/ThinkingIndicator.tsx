interface ThinkingIndicatorProps {
  reasoningSteps?: string[];
}

export default function ThinkingIndicator({ reasoningSteps = [] }: ThinkingIndicatorProps) {
  // Determine the status text to display
  const getStatusText = () => {
    if (reasoningSteps.length === 0) {
      return "Thinking...";
    }
    
    const latestStep = reasoningSteps[reasoningSteps.length - 1];
    
    if (latestStep.toLowerCase().includes("search")) {
      return "Searching the web...";
    } else if (latestStep.toLowerCase().includes("analyz")) {
      return "Analyzing...";
    } else if (latestStep.toLowerCase().includes("reason")) {
      return "Reasoning...";
    } else if (latestStep.toLowerCase().includes("process")) {
      return "Processing...";
    } else {
      return latestStep || "Thinking...";
    }
  };

  return (
    <div className="group w-full" data-testid="thinking-indicator">
      <div className="max-w-3xl mx-auto px-4 py-6">
        <div className="flex gap-6">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-sm font-semibold text-foreground">CEO Chatbot</span>
            </div>
            <div className="flex gap-2 items-center">
              <div className="flex gap-1">
                <div
                  className="w-2 h-2 bg-primary rounded-full animate-bounce"
                  style={{ animationDelay: "0ms", animationDuration: "1.4s" }}
                />
                <div
                  className="w-2 h-2 bg-primary rounded-full animate-bounce"
                  style={{ animationDelay: "200ms", animationDuration: "1.4s" }}
                />
                <div
                  className="w-2 h-2 bg-primary rounded-full animate-bounce"
                  style={{ animationDelay: "400ms", animationDuration: "1.4s" }}
                />
              </div>
              <span className="text-sm text-muted-foreground italic">
                {getStatusText()}
              </span>
            </div>
            {reasoningSteps.length > 1 && (
              <div className="mt-2 space-y-1">
                {reasoningSteps.slice(-3).map((step, index) => (
                  <div key={index} className="text-xs text-muted-foreground flex items-center gap-1">
                    <span className="text-primary">•</span>
                    <span>{step}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
