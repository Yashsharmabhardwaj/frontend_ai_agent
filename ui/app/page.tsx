"use client";

import { useState, useCallback } from "react";
import { ChatWindow } from "@/components/Chat/ChatWindow";
import { InputBar } from "@/components/Chat/InputBar";
import { CodeViewer } from "@/components/CodePanel/CodeViewer";
import { PreviewPanel } from "@/components/Preview/PreviewPanel";
import { FrameworkSelector } from "@/components/Config/FrameworkSelector";
import { FeatureToggles } from "@/components/Config/FeatureToggles";
import { ComplexitySlider } from "@/components/Config/ComplexitySlider";
import { readStream, StreamEvent } from "@/lib/stream";
import { getSession, saveSession, updateSessionId } from "@/lib/session";
import { MessageData } from "@/components/Chat/Message";
import { Code, Eye, MessageSquare, Settings, Sparkles } from "lucide-react";

type Tab = "chat" | "code" | "preview";

export default function Home() {
  const [messages, setMessages] = useState<MessageData[]>([]);
  const [code, setCode] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);
  const [framework, setFramework] = useState("react");
  const [complexity, setComplexity] = useState(0);
  const [features, setFeatures] = useState<string[]>([]);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<Tab>("chat");
  const [showConfig, setShowConfig] = useState(false);
  const [isValidated, setIsValidated] = useState(false);
  const [codeWarning, setCodeWarning] = useState<string | null>(null);

  const handleSend = useCallback(
    async (message: string, imageB64?: string) => {
      if (isStreaming) return;

      // Reset validation state
      setIsValidated(false);
      setCodeWarning(null);

      // Add user message
      setMessages((prev) => [...prev, { role: "user", content: message }]);
      setIsStreaming(true);

      try {
        const apiUrl =
          process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001";

        // Determine if this is a new generation or a chat refinement
        const isChat = sessionId !== null && code !== "";

        let response: Response;

        if (isChat) {
          response = await fetch(`${apiUrl}/chat`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              session_id: sessionId,
              message,
              attach_image_b64: imageB64 || null,
            }),
          });
        } else {
          // Detect reference type
          let referenceType = "text";
          let referenceValue: string | null = message;
          let referenceImageB64: string | null = null;

          const urlMatch = message.match(/https?:\/\/[^\s]+/);
          if (urlMatch) {
            if (urlMatch[0].includes("dribbble.com")) {
              referenceType = "dribbble";
            } else {
              referenceType = "url";
            }
            referenceValue = urlMatch[0];
          }

          if (imageB64) {
            referenceType = "image";
            referenceImageB64 = imageB64;
          }

          response = await fetch(`${apiUrl}/generate`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              session_id: sessionId,
              intent: message,
              reference_type: referenceType,
              reference_value: referenceValue,
              reference_image_b64: referenceImageB64,
              framework,
              features,
              complexity,
              visual_dna: {
                palette: [],
                font_heading: null,
                spacing: "airy",
                animation_character: "drift",
              },
              constraints: {
                target_fps: 60,
                mobile_first: true,
                single_file: framework === "vanilla" || framework === "webgl",
                no_external_images: false,
                wcag_aa: false,
              },
              extra_instructions: null,
            }),
          });
        }

        if (!response.ok) {
          throw new Error(`API error: ${response.status}`);
        }

        let fullResponse = "";

        for await (const event of readStream(response)) {
          switch (event.type) {
            case "status":
              setMessages((prev) => [
                ...prev.filter((m) => m.role !== "status"),
                { role: "status", content: event.text || "" },
              ]);
              break;

            case "token":
              fullResponse += event.text || "";
              setCode(extractCode(fullResponse) || fullResponse);
              break;

            case "patch":
              fullResponse += event.text || "";
              // For patches, show the diff in the code panel
              setCode(extractCode(fullResponse) || fullResponse);
              break;

            case "validated":
              setIsValidated(true);
              setCodeWarning(null);
              break;

            case "warning":
              setCodeWarning(event.text || "Output may be incomplete");
              setIsValidated(false);
              break;

            case "plan":
              // Large project — show the architecture plan in chat
              if (event.files && event.files.length > 0) {
                const fileList = event.files.slice(0, 10).join("\n  • ");
                const more = event.files.length > 10 ? `\n  ... and ${event.files.length - 10} more` : "";
                setMessages((prev) => [
                  ...prev.filter((m) => m.role !== "status"),
                  {
                    role: "assistant",
                    content: `Architecture planned — generating ${event.files!.length} files in ${event.chunks} passes:\n\n  • ${fileList}${more}`,
                  },
                ]);
              }
              break;

            case "done":
              if (event.session_id) {
                setSessionId(event.session_id);
                updateSessionId(event.session_id);
              }
              // Remove status messages and add assistant response
              setMessages((prev) => [
                ...prev.filter((m) => m.role !== "status"),
                { role: "assistant", content: "Code generated successfully! Check the Code and Preview panels." },
              ]);
              setCode(extractCode(fullResponse) || fullResponse);
              break;

            case "error":
              setMessages((prev) => [
                ...prev.filter((m) => m.role !== "status"),
                { role: "assistant", content: `Error: ${event.text}` },
              ]);
              break;
          }
        }
      } catch (error) {
        setMessages((prev) => [
          ...prev.filter((m) => m.role !== "status"),
          {
            role: "assistant",
            content: `Connection error: ${error instanceof Error ? error.message : "Unknown error"}. Make sure the API is running.`,
          },
        ]);
      } finally {
        setIsStreaming(false);
      }
    },
    [isStreaming, sessionId, code, framework, features, complexity]
  );

  const handleNewSession = () => {
    setMessages([]);
    setCode("");
    setSessionId(null);
    setIsStreaming(false);
  };

  return (
    <div className="h-dvh flex flex-col">
      {/* Header */}
      <header className="flex items-center justify-between px-4 py-3 border-b border-border">
        <div className="flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-primary" aria-hidden="true" />
          <h1 className="text-sm font-semibold">Frontend AI Agent</h1>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowConfig(!showConfig)}
            className="p-2 rounded-md text-muted-foreground hover:text-foreground hover:bg-accent transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring md:hidden"
            aria-label="Toggle configuration panel"
          >
            <Settings className="w-4 h-4" aria-hidden="true" />
          </button>
          <button
            onClick={handleNewSession}
            className="px-3 py-1.5 rounded-md text-xs font-medium bg-secondary text-secondary-foreground hover:bg-accent transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          >
            New Session
          </button>
        </div>
      </header>

      {/* Mobile tabs */}
      <nav className="flex md:hidden border-b border-border" aria-label="View tabs">
        {[
          { id: "chat" as Tab, icon: MessageSquare, label: "Chat" },
          { id: "code" as Tab, icon: Code, label: "Code" },
          { id: "preview" as Tab, icon: Eye, label: "Preview" },
        ].map(({ id, icon: Icon, label }) => (
          <button
            key={id}
            onClick={() => setActiveTab(id)}
            className={`flex-1 flex items-center justify-center gap-1.5 py-2.5 text-xs font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring ${
              activeTab === id
                ? "text-primary border-b-2 border-primary"
                : "text-muted-foreground"
            }`}
            aria-selected={activeTab === id}
            role="tab"
          >
            <Icon className="w-3.5 h-3.5" aria-hidden="true" />
            {label}
          </button>
        ))}
      </nav>

      {/* Main content */}
      <div className="flex-1 flex overflow-hidden">
        {/* Config sidebar — desktop */}
        <aside
          className="hidden md:block w-64 border-r border-border overflow-y-auto p-4 space-y-6 flex-shrink-0"
          aria-label="Configuration"
        >
          <FrameworkSelector value={framework} onChange={setFramework} />
          <ComplexitySlider value={complexity} onChange={setComplexity} />
          <FeatureToggles selected={features} onChange={setFeatures} />
        </aside>

        {/* Mobile config overlay */}
        {showConfig && (
          <div className="md:hidden absolute inset-0 z-50 bg-background p-4 space-y-6 overflow-y-auto">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-sm font-semibold">Configuration</h2>
              <button
                onClick={() => setShowConfig(false)}
                className="p-2 rounded-md text-muted-foreground hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                aria-label="Close configuration"
              >
                ×
              </button>
            </div>
            <FrameworkSelector value={framework} onChange={setFramework} />
            <ComplexitySlider value={complexity} onChange={setComplexity} />
            <FeatureToggles selected={features} onChange={setFeatures} />
          </div>
        )}

        {/* Chat panel */}
        <div
          className={`flex-1 flex flex-col min-w-0 border-r border-border ${
            activeTab === "chat" ? "flex" : "hidden md:flex"
          }`}
        >
          <ChatWindow messages={messages} isStreaming={isStreaming} />
          <InputBar onSend={handleSend} disabled={isStreaming} />
        </div>

        {/* Code panel */}
        <div
          className={`flex-1 flex flex-col min-w-0 border-r border-border ${
            activeTab === "code" ? "flex" : "hidden md:flex"
          }`}
        >
          <CodeViewer
            code={code}
            framework={framework}
            isStreaming={isStreaming}
            isValidated={isValidated}
            warning={codeWarning}
          />
        </div>

        {/* Preview panel */}
        <div
          className={`flex-1 flex flex-col min-w-0 ${
            activeTab === "preview" ? "flex" : "hidden md:flex"
          }`}
        >
          <PreviewPanel code={code} framework={framework} />
        </div>
      </div>
    </div>
  );
}

function extractCode(text: string): string {
  const pattern = /```(?:\w+)?\n([\s\S]*?)```/;
  const match = text.match(pattern);
  if (match) {
    return match[1].trim();
  }
  return "";
}
