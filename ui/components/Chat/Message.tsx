"use client";

import { User, Bot } from "lucide-react";

export interface MessageData {
  role: "user" | "assistant" | "status";
  content: string;
  hasCode?: boolean;
}

interface MessageProps {
  data: MessageData;
}

export function Message({ data }: MessageProps) {
  if (data.role === "status") {
    return (
      <div className="flex items-center gap-2 text-muted-foreground text-sm py-1">
        <div className="w-4 h-4 border-2 border-muted-foreground border-t-transparent rounded-full animate-spin" />
        <span>{data.content}</span>
      </div>
    );
  }

  const isUser = data.role === "user";

  return (
    <div
      className={`flex gap-3 ${isUser ? "justify-end" : "justify-start"}`}
      role="article"
      aria-label={`${isUser ? "Your" : "Agent"} message`}
    >
      {!isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center">
          <Bot className="w-4 h-4 text-primary" aria-hidden="true" />
        </div>
      )}

      <div
        className={`max-w-[80%] rounded-lg px-4 py-2.5 text-sm leading-relaxed ${
          isUser
            ? "bg-primary text-primary-foreground"
            : "bg-secondary text-secondary-foreground"
        }`}
      >
        <div className="whitespace-pre-wrap break-words">{data.content}</div>
      </div>

      {isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary flex items-center justify-center">
          <User className="w-4 h-4 text-primary-foreground" aria-hidden="true" />
        </div>
      )}
    </div>
  );
}
