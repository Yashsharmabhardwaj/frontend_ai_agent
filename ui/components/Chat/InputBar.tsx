"use client";

import { useState, useRef, useCallback } from "react";
import { Send, Image, Link, Loader2 } from "lucide-react";

interface InputBarProps {
  onSend: (message: string, imageB64?: string) => void;
  disabled?: boolean;
  placeholder?: string;
}

export function InputBar({
  onSend,
  disabled = false,
  placeholder = "Describe what you want to build...",
}: InputBarProps) {
  const [text, setText] = useState("");
  const [imageB64, setImageB64] = useState<string | null>(null);
  const [imageName, setImageName] = useState<string | null>(null);
  const [isDragOver, setIsDragOver] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSubmit = useCallback(() => {
    const trimmed = text.trim();
    if (!trimmed && !imageB64) return;

    onSend(trimmed, imageB64 || undefined);
    setText("");
    setImageB64(null);
    setImageName(null);
  }, [text, imageB64, onSend]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleFileSelect = (file: File) => {
    if (!file.type.startsWith("image/")) return;

    const reader = new FileReader();
    reader.onload = () => {
      const result = reader.result as string;
      // Remove data URL prefix to get raw base64
      const b64 = result.split(",")[1];
      setImageB64(b64);
      setImageName(file.name);
    };
    reader.readAsDataURL(file);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFileSelect(file);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = () => {
    setIsDragOver(false);
  };

  // Auto-detect URL paste
  const handlePaste = (e: React.ClipboardEvent) => {
    const pastedText = e.clipboardData.getData("text");
    const urlPattern = /^https?:\/\/[^\s]+$/;
    if (urlPattern.test(pastedText.trim())) {
      // URL detected — could auto-switch mode, for now just let it paste
    }

    // Handle pasted images
    const items = e.clipboardData.items;
    for (const item of items) {
      if (item.type.startsWith("image/")) {
        const file = item.getAsFile();
        if (file) {
          e.preventDefault();
          handleFileSelect(file);
        }
      }
    }
  };

  return (
    <div
      className={`border-t border-border p-4 ${
        isDragOver ? "bg-accent/50" : ""
      }`}
      onDrop={handleDrop}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
    >
      {imageName && (
        <div className="flex items-center gap-2 mb-2 text-xs text-muted-foreground">
          <Image className="w-3 h-3" aria-hidden="true" />
          <span>{imageName}</span>
          <button
            onClick={() => {
              setImageB64(null);
              setImageName(null);
            }}
            className="text-red-400 hover:text-red-300 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring rounded"
            aria-label="Remove attached image"
          >
            ×
          </button>
        </div>
      )}

      <div className="flex items-end gap-2">
        <div className="flex-1 relative">
          <textarea
            ref={textareaRef}
            value={text}
            onChange={(e) => setText(e.target.value)}
            onKeyDown={handleKeyDown}
            onPaste={handlePaste}
            placeholder={placeholder}
            disabled={disabled}
            rows={1}
            className="w-full resize-none bg-secondary rounded-lg px-4 py-3 pr-20 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring disabled:opacity-50 min-h-[44px] max-h-[200px]"
            style={{ height: "auto" }}
            onInput={(e) => {
              const target = e.target as HTMLTextAreaElement;
              target.style.height = "auto";
              target.style.height = `${Math.min(target.scrollHeight, 200)}px`;
            }}
            aria-label="Message input"
          />
        </div>

        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          className="hidden"
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) handleFileSelect(file);
          }}
          aria-hidden="true"
        />

        <button
          onClick={() => fileInputRef.current?.click()}
          disabled={disabled}
          className="p-3 rounded-lg bg-secondary text-muted-foreground hover:text-foreground hover:bg-accent transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:opacity-50"
          aria-label="Upload image"
          title="Upload reference image"
        >
          <Image className="w-4 h-4" aria-hidden="true" />
        </button>

        <button
          onClick={handleSubmit}
          disabled={disabled || (!text.trim() && !imageB64)}
          className="p-3 rounded-lg bg-primary text-primary-foreground hover:bg-primary/90 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:opacity-50"
          aria-label="Send message"
        >
          {disabled ? (
            <Loader2 className="w-4 h-4 animate-spin" aria-hidden="true" />
          ) : (
            <Send className="w-4 h-4" aria-hidden="true" />
          )}
        </button>
      </div>

      <p className="text-xs text-muted-foreground mt-2">
        Tip: Paste a URL for reference, drag-drop an image, or describe your vision.
        Press Enter to send, Shift+Enter for new line.
      </p>
    </div>
  );
}
