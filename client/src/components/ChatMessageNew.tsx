import VisualizationRenderer from "./VisualizationRenderer";
import { Loader2 } from "lucide-react";

export interface ChatMessageNewProps {
  role: "user" | "assistant";
  content: string;
  isThinking?: boolean;
  thinkingText?: string;
}

export default function ChatMessageNew({ 
  role, 
  content, 
  isThinking = false,
  thinkingText = "Thinking..."
}: ChatMessageNewProps) {
  const isUser = role === "user";

  return (
    <div
      className={`group w-full ${isUser ? "bg-transparent" : "bg-transparent"}`}
      data-testid={`message-${role}`}
    >
      <div className="max-w-3xl mx-auto px-3 md:px-4 py-4 md:py-6">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1.5 md:mb-2">
            <span className="text-sm font-semibold text-foreground">
              {isUser ? "You" : "CEO Chatbot"}
            </span>
          </div>
          {isUser ? (
            <p
              className="text-foreground text-sm md:text-base leading-6 md:leading-7 whitespace-pre-wrap break-words"
              data-testid={`content-${role}`}
            >
              {content}
            </p>
          ) : (
            <>
              {isThinking && !content && (
                <div className="flex items-center gap-2 text-muted-foreground" data-testid="thinking-indicator">
                  <Loader2 className="h-4 w-4 animate-spin" />
                  <span className="text-sm italic">{thinkingText}</span>
                </div>
              )}
              {content && <VisualizationRenderer content={content} />}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
