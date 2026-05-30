"use client";

const FRAMEWORKS = [
  { id: "react", label: "React", icon: "⚛️" },
  { id: "vue", label: "Vue 3", icon: "💚" },
  { id: "angular", label: "Angular", icon: "🅰️" },
  { id: "nextjs", label: "Next.js", icon: "▲" },
  { id: "threejs", label: "Three.js", icon: "🎮" },
  { id: "webgl", label: "WebGL", icon: "🔺" },
  { id: "gsap", label: "GSAP", icon: "🎬" },
  { id: "vanilla", label: "Vanilla", icon: "📄" },
] as const;

interface FrameworkSelectorProps {
  value: string;
  onChange: (framework: string) => void;
}

export function FrameworkSelector({ value, onChange }: FrameworkSelectorProps) {
  return (
    <div className="space-y-2">
      <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
        Framework
      </label>
      <div className="grid grid-cols-2 gap-1.5">
        {FRAMEWORKS.map((fw) => (
          <button
            key={fw.id}
            onClick={() => onChange(fw.id)}
            className={`flex items-center gap-2 px-3 py-2 rounded-md text-xs font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring ${
              value === fw.id
                ? "bg-primary text-primary-foreground"
                : "bg-secondary text-secondary-foreground hover:bg-accent"
            }`}
            aria-pressed={value === fw.id}
            aria-label={`Select ${fw.label} framework`}
          >
            <span aria-hidden="true">{fw.icon}</span>
            <span>{fw.label}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
