import { Bot, User } from "lucide-react";

export interface ChatMessageProps {
  role: "user" | "assistant";
  content: string;
}

export default function ChatMessage({ role, content }: ChatMessageProps) {
  const isUser = role === "user";

  return (
    <div
      className={`flex gap-4 p-6 ${isUser ? "bg-[#F7F7F8]" : "bg-white"}`}
      data-testid={`message-${role}`}
    >
      <div className="flex max-w-3xl w-full mx-auto gap-4">
        <div
          className={`flex-shrink-0 w-8 h-8 rounded-sm flex items-center justify-center ${
            isUser ? "bg-[#10A37F] text-white" : "bg-[#10A37F] text-white"
          }`}
          data-testid={`avatar-${role}`}
        >
          {isUser ? <User size={20} /> : <Bot size={20} />}
        </div>
        <div className="flex-1 min-w-0">
          <p
            className="text-[#202123] whitespace-pre-wrap break-words leading-7"
            data-testid={`content-${role}`}
          >
            {content}
          </p>
        </div>
      </div>
    </div>
  );
}
