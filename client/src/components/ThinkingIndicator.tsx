interface ThinkingIndicatorProps {
  reasoningSteps?: string[];
}

export default function ThinkingIndicator({ reasoningSteps = [] }: ThinkingIndicatorProps) {
  return (
    <div className="group w-full" data-testid="thinking-indicator">
      <div className="max-w-3xl mx-auto px-4 py-6">
        <div className="flex gap-6">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-sm font-semibold text-foreground">PureCSGPT</span>
            </div>
            <div className="flex gap-1 items-center">
              <div
                className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce"
                style={{ animationDelay: "0ms", animationDuration: "1.4s" }}
              />
              <div
                className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce"
                style={{ animationDelay: "200ms", animationDuration: "1.4s" }}
              />
              <div
                className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce"
                style={{ animationDelay: "400ms", animationDuration: "1.4s" }}
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
