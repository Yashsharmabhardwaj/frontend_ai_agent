"use client";

import { useState, useRef, useEffect } from "react";
import { PreviewToolbar, Viewport } from "./PreviewToolbar";

interface PreviewPanelProps {
  code: string;
  framework: string;
}

const VIEWPORT_WIDTHS: Record<Viewport, string> = {
  desktop: "100%",
  tablet: "768px",
  mobile: "375px",
};

export function PreviewPanel({ code, framework }: PreviewPanelProps) {
  const [viewport, setViewport] = useState<Viewport>("desktop");
  const [refreshKey, setRefreshKey] = useState(0);
  const iframeRef = useRef<HTMLIFrameElement>(null);

  const handleRefresh = () => {
    setRefreshKey((k) => k + 1);
  };

  // Build the preview HTML
  const previewHtml = buildPreviewHtml(code, framework);

  if (!code) {
    return (
      <div className="flex-1 flex flex-col">
        <PreviewToolbar
          viewport={viewport}
          onViewportChange={setViewport}
          onRefresh={handleRefresh}
        />
        <div className="flex-1 flex items-center justify-center text-muted-foreground text-sm">
          <p>Live preview will appear here</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col overflow-hidden">
      <PreviewToolbar
        viewport={viewport}
        onViewportChange={setViewport}
        onRefresh={handleRefresh}
      />

      <div className="flex-1 flex items-start justify-center p-4 bg-[#1a1a1a] overflow-auto">
        <div
          className="bg-white rounded-lg overflow-hidden shadow-2xl transition-all duration-300"
          style={{
            width: VIEWPORT_WIDTHS[viewport],
            maxWidth: "100%",
            height: viewport === "desktop" ? "100%" : "auto",
            minHeight: viewport === "mobile" ? "667px" : viewport === "tablet" ? "1024px" : "100%",
          }}
        >
          <iframe
            key={refreshKey}
            ref={iframeRef}
            srcDoc={previewHtml}
            className="w-full h-full min-h-[500px] border-0"
            sandbox="allow-scripts allow-same-origin"
            title="Code preview"
          />
        </div>
      </div>
    </div>
  );
}

function buildPreviewHtml(code: string, framework: string): string {
  // If code already looks like a complete HTML document, use as-is
  if (
    code.trim().startsWith("<!DOCTYPE") ||
    code.trim().startsWith("<html")
  ) {
    return code;
  }

  // Wrap based on framework
  switch (framework) {
    case "react":
    case "nextjs":
      return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <script src="https://unpkg.com/react@18/umd/react.development.js"><\/script>
  <script src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"><\/script>
  <script src="https://unpkg.com/@babel/standalone/babel.min.js"><\/script>
  <style>* { margin: 0; padding: 0; box-sizing: border-box; }</style>
</head>
<body>
  <div id="root"></div>
  <script type="text/babel">
${code}

try {
  const root = ReactDOM.createRoot(document.getElementById('root'));
  root.render(React.createElement(typeof App !== 'undefined' ? App : () => null));
} catch(e) { console.error(e); }
  <\/script>
</body>
</html>`;

    case "threejs":
      return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <script src="https://unpkg.com/three@0.160.0/build/three.min.js"><\/script>
  <style>body { margin: 0; overflow: hidden; } canvas { display: block; }</style>
</head>
<body>
  <script>${code}<\/script>
</body>
</html>`;

    case "gsap":
      return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <script src="https://unpkg.com/gsap@3/dist/gsap.min.js"><\/script>
  <script src="https://unpkg.com/gsap@3/dist/ScrollTrigger.min.js"><\/script>
  <style>* { margin: 0; padding: 0; box-sizing: border-box; }</style>
</head>
<body>
  <script>${code}<\/script>
</body>
</html>`;

    default:
      return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <style>* { margin: 0; padding: 0; box-sizing: border-box; }</style>
</head>
<body>
  ${code}
</body>
</html>`;
  }
}
