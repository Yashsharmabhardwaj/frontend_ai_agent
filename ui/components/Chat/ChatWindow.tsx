"use client";

import { useEffect, useRef } from "react";
import { Message, MessageData } from "./Message";

interface ChatWindowProps {
  messages: MessageData[];
  isStreaming: boolean;
}

export function ChatWindow({ messages, isStreaming }: ChatWindowProps) {
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  return (
    <div
      ref={scrollRef}
      className="flex-1 overflow-y-auto p-4 space-y-4"
      role="log"
      aria-label="Chat messages"
      aria-live="polite"
    >
      {messages.length === 0 && (
        <div className="flex items-center justify-center h-full text-muted-foreground">
          <div className="text-center space-y-2">
            <h2 className="text-xl font-semibold text-foreground">
              Frontend AI Agent
            </h2>
            <p className="text-sm max-w-md">
              Describe what you want to build, paste a reference URL, or upload
              an image. I&apos;ll generate complete, production-ready frontend code.
            </p>
          </div>
        </div>
      )}

      {messages.map((msg, i) => (
        <Message key={i} data={msg} />
      ))}

      {isStreaming && (
        <div className="flex items-center gap-2 text-muted-foreground text-sm">
          <div className="flex gap-1">
            <span className="w-1.5 h-1.5 bg-primary rounded-full animate-bounce" />
            <span className="w-1.5 h-1.5 bg-primary rounded-full animate-bounce [animation-delay:0.1s]" />
            <span className="w-1.5 h-1.5 bg-primary rounded-full animate-bounce [animation-delay:0.2s]" />
          </div>
          <span>Generating...</span>
        </div>
      )}
    </div>
  );
}
