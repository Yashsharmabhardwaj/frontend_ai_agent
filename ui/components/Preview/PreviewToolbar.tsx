"use client";

import { Monitor, Tablet, Smartphone, RotateCcw } from "lucide-react";

export type Viewport = "desktop" | "tablet" | "mobile";

interface PreviewToolbarProps {
  viewport: Viewport;
  onViewportChange: (viewport: Viewport) => void;
  onRefresh: () => void;
}

export function PreviewToolbar({
  viewport,
  onViewportChange,
  onRefresh,
}: PreviewToolbarProps) {
  const viewports: { id: Viewport; icon: typeof Monitor; label: string }[] = [
    { id: "desktop", icon: Monitor, label: "Desktop (1440px)" },
    { id: "tablet", icon: Tablet, label: "Tablet (768px)" },
    { id: "mobile", icon: Smartphone, label: "Mobile (375px)" },
  ];

  return (
    <div className="flex items-center justify-between px-4 py-2 border-b border-border">
      <span className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
        Preview
      </span>

      <div className="flex items-center gap-1">
        {viewports.map(({ id, icon: Icon, label }) => (
          <button
            key={id}
            onClick={() => onViewportChange(id)}
            className={`p-1.5 rounded transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring ${
              viewport === id
                ? "bg-accent text-foreground"
                : "text-muted-foreground hover:text-foreground"
            }`}
            aria-label={label}
            title={label}
          >
            <Icon className="w-4 h-4" aria-hidden="true" />
          </button>
        ))}

        <div className="w-px h-4 bg-border mx-1" />

        <button
          onClick={onRefresh}
          className="p-1.5 rounded text-muted-foreground hover:text-foreground transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          aria-label="Refresh preview"
          title="Refresh preview"
        >
          <RotateCcw className="w-4 h-4" aria-hidden="true" />
        </button>
      </div>
    </div>
  );
}
