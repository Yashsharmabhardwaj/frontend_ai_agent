"use client";

const FEATURES = [
  { id: "particles", label: "Particles" },
  { id: "mouse-interaction", label: "Mouse FX" },
  { id: "animations", label: "Animations" },
  { id: "shaders", label: "Shaders" },
  { id: "post-processing", label: "Post-FX" },
  { id: "physics", label: "Physics" },
  { id: "scroll-trigger", label: "Scroll" },
  { id: "responsive", label: "Responsive" },
  { id: "dark-mode", label: "Dark Mode" },
] as const;

interface FeatureTogglesProps {
  selected: string[];
  onChange: (features: string[]) => void;
}

export function FeatureToggles({ selected, onChange }: FeatureTogglesProps) {
  const toggle = (featureId: string) => {
    if (selected.includes(featureId)) {
      onChange(selected.filter((f) => f !== featureId));
    } else {
      onChange([...selected, featureId]);
    }
  };

  return (
    <div className="space-y-2">
      <label className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
        Features
      </label>
      <div className="flex flex-wrap gap-1.5">
        {FEATURES.map((feature) => {
          const isActive = selected.includes(feature.id);
          return (
            <button
              key={feature.id}
              onClick={() => toggle(feature.id)}
              className={`px-2.5 py-1 rounded-full text-xs font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring ${
                isActive
                  ? "bg-primary text-primary-foreground"
                  : "bg-secondary text-muted-foreground hover:text-foreground hover:bg-accent"
              }`}
              aria-pressed={isActive}
              aria-label={`Toggle ${feature.label} feature`}
            >
              {feature.label}
            </button>
          );
        })}
      </div>
    </div>
  );
}
