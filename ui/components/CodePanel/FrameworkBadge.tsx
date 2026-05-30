"use client";

const FRAMEWORK_COLORS: Record<string, string> = {
  react: "bg-blue-500/20 text-blue-300",
  vue: "bg-green-500/20 text-green-300",
  angular: "bg-red-500/20 text-red-300",
  nextjs: "bg-white/20 text-white",
  threejs: "bg-purple-500/20 text-purple-300",
  webgl: "bg-orange-500/20 text-orange-300",
  gsap: "bg-emerald-500/20 text-emerald-300",
  vanilla: "bg-yellow-500/20 text-yellow-300",
};

const FRAMEWORK_LABELS: Record<string, string> = {
  react: "React",
  vue: "Vue 3",
  angular: "Angular",
  nextjs: "Next.js 14",
  threejs: "Three.js",
  webgl: "WebGL",
  gsap: "GSAP",
  vanilla: "Vanilla",
};

interface FrameworkBadgeProps {
  framework: string;
}

export function FrameworkBadge({ framework }: FrameworkBadgeProps) {
  const colorClass = FRAMEWORK_COLORS[framework] || "bg-muted text-muted-foreground";
  const label = FRAMEWORK_LABELS[framework] || framework;

  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium ${colorClass}`}
    >
      {label}
    </span>
  );
}
