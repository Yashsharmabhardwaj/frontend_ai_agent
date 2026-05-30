"use client";

const COMPLEXITY_LABELS: Record<number, string> = {
  0: "Auto",
  1: "Minimal",
  2: "Simple",
  3: "Medium",
  4: "Heavy",
  5: "Cinematic",
};

const COMPLEXITY_DESCRIPTIONS: Record<number, string> = {
  0: "Automatically detected from your intent and reference",
  1: "Clean components, CSS transitions",
  2: "Smooth interactions, hover effects",
  3: "GSAP scroll, parallax, video BG",
  4: "Three.js scenes, scroll-jacked nav",
  5: "Full WebGL, custom shaders, GPU particles",
};

interface ComplexitySliderProps {
  value: number;
  onChange: (value: number) => void;
}

export function ComplexitySlider({ value, onChange }: ComplexitySliderProps) {
  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <label
          htmlFor="complexity-slider"
          className="text-xs font-medium text-muted-foreground uppercase tracking-wider"
        >
          Complexity
        </label>
        <span className="text-xs font-medium text-primary">
          {COMPLEXITY_LABELS[value]}
        </span>
      </div>

      <input
        id="complexity-slider"
        type="range"
        min={0}
        max={5}
        step={1}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full h-2 bg-secondary rounded-lg appearance-none cursor-pointer accent-primary"
        aria-label={`Complexity level: ${COMPLEXITY_LABELS[value]}`}
        aria-valuemin={0}
        aria-valuemax={5}
        aria-valuenow={value}
        aria-valuetext={COMPLEXITY_LABELS[value]}
      />

      <div className="flex justify-between text-[10px] text-muted-foreground">
        {[0, 1, 2, 3, 4, 5].map((n) => (
          <span key={n} className={n === value ? "text-primary font-medium" : ""}>
            {n === 0 ? "A" : n}
          </span>
        ))}
      </div>

      <p className="text-xs text-muted-foreground">
        {COMPLEXITY_DESCRIPTIONS[value]}
      </p>
    </div>
  );
}
