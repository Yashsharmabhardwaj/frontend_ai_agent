"use client";

import { useEffect, useRef, useState } from "react";
import { CopyButton } from "./CopyButton";
import { FrameworkBadge } from "./FrameworkBadge";
import { CheckCircle2, AlertTriangle } from "lucide-react";

interface CodeViewerProps {
  code: string;
  framework: string;
  isStreaming: boolean;
  isValidated?: boolean;
  warning?: string | null;
}

export function CodeViewer({
  code,
  framework,
  isStreaming,
  isValidated = false,
  warning = null,
}: CodeViewerProps) {
  const codeRef = useRef<HTMLPreElement>(null);
  const [highlightedHtml, setHighlightedHtml] = useState<string>("");

  // Auto-scroll during streaming
  useEffect(() => {
    if (isStreaming && codeRef.current) {
      codeRef.current.scrollTop = codeRef.current.scrollHeight;
    }
  }, [code, isStreaming]);

  // Syntax highlighting with shiki (lazy loaded)
  useEffect(() => {
    if (!code || isStreaming) {
      setHighlightedHtml("");
      return;
    }

    let cancelled = false;

    async function highlight() {
      try {
        const { codeToHtml } = await import("shiki");
        const lang = getLanguage(framework);
        const html = await codeToHtml(code, {
          lang,
          theme: "github-dark",
        });
        if (!cancelled) {
          setHighlightedHtml(html);
        }
      } catch {
        if (!cancelled) {
          setHighlightedHtml("");
        }
      }
    }

    highlight();
    return () => {
      cancelled = true;
    };
  }, [code, framework, isStreaming]);

  if (!code) {
    return (
      <div className="flex-1 flex items-center justify-center text-muted-foreground text-sm">
        <p>Generated code will appear here</p>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col overflow-hidden">
      <div className="flex items-center justify-between px-4 py-2 border-b border-border">
        <div className="flex items-center gap-2">
          <FrameworkBadge framework={framework} />
          {isValidated && (
            <span className="flex items-center gap-1 text-xs text-green-400" title="Code passes structural validation">
              <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Valid</span>
            </span>
          )}
        </div>
        <div className="flex items-center gap-2">
          {isStreaming && (
            <span className="text-xs text-muted-foreground animate-pulse">
              Streaming...
            </span>
          )}
          <CopyButton text={code} />
        </div>
      </div>

      {warning && (
        <div className="flex items-center gap-2 px-4 py-2 bg-yellow-500/10 border-b border-yellow-500/20 text-yellow-300 text-xs">
          <AlertTriangle className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
          <span>{warning}</span>
        </div>
      )}

      <pre
        ref={codeRef}
        className="flex-1 overflow-auto p-4 text-sm leading-relaxed"
      >
        {highlightedHtml && !isStreaming ? (
          <div
            dangerouslySetInnerHTML={{ __html: highlightedHtml }}
            className="[&>pre]:bg-transparent [&>pre]:p-0 [&>pre]:m-0"
          />
        ) : (
          <code className="font-mono text-foreground whitespace-pre-wrap">
            {code}
          </code>
        )}
      </pre>
    </div>
  );
}

function getLanguage(framework: string): string {
  switch (framework) {
    case "react":
    case "nextjs":
      return "tsx";
    case "vue":
      return "vue";
    case "angular":
      return "typescript";
    case "threejs":
    case "gsap":
      return "javascript";
    case "webgl":
    case "vanilla":
      return "html";
    default:
      return "html";
  }
}
