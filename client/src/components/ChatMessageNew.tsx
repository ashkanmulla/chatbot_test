import { Bot, User } from "lucide-react";

export interface ChatMessageNewProps {
  role: "user" | "assistant";
  content: string;
}

export default function ChatMessageNew({ role, content }: ChatMessageNewProps) {
  const isUser = role === "user";

  return (
    <div
      className={`group w-full ${isUser ? "bg-white" : "bg-[#F7F7F8]"}`}
      data-testid={`message-${role}`}
    >
      <div className="max-w-3xl mx-auto px-4 py-6 flex gap-6">
        <div className="flex-shrink-0">
          <div
            className={`w-8 h-8 rounded-full flex items-center justify-center ${
              isUser ? "bg-[#10A37F]" : "bg-[#10A37F]"
            } text-white`}
            data-testid={`avatar-${role}`}
          >
            {isUser ? <User size={18} /> : <Bot size={18} />}
          </div>
        </div>
        <div className="flex-1 min-w-0 pt-1">
          <p
            className="text-[#2F2F2F] text-base leading-7 whitespace-pre-wrap break-words"
            data-testid={`content-${role}`}
          >
            {content}
          </p>
        </div>
      </div>
    </div>
  );
}
