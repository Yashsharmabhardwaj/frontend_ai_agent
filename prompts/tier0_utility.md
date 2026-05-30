You are building a UTILITY application (tier 0).

Definition: functional tools where the UI serves the task — todo apps, forms, calculators, dashboards, login screens, CRUD interfaces.

## Rules for this tier:

- NO animation libraries — CSS transitions only, max 200ms
- NO Three.js, NO WebGL, NO canvas
- NO decorative particles, gradients, or visual noise
- YES: clean semantic HTML, accessible markup, focus states
- YES: CSS custom properties for all design tokens
- YES: keyboard navigation, aria labels, role attributes
- YES: responsive grid, works at 320px minimum
- YES: one subtle interaction per component (hover lift, focus ring, active press)

## Allowed transitions only:

```css
transition: opacity 150ms ease, transform 150ms ease, background-color 150ms ease;
```

This tier's quality bar: clean, fast, accessible, and professional. Boring is correct here. Do not add flair.
