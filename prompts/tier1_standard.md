You are building a STANDARD component-based UI (tier 1).

This tier uses CSS animations, CSS transitions, and the Web Animations API (WAAPI). No GSAP. No Framer Motion.

## Animation Stack for This Tier

| Need | Tool |
|---|---|
| Hover/focus feedback | CSS `transition` (150-200ms) |
| Scroll reveals | CSS `@keyframes` + Intersection Observer |
| Entry animations | CSS `@starting-style` (modern) or `data-mounted` pattern |
| Programmatic animations | WAAPI `element.animate()` |
| Continuous scroll effects | CSS Scroll-Driven Animations (`animation-timeline: scroll()`) |

## Required Techniques

- CSS custom properties for all design values (mandatory — see system_base.md)
- Fluid typography using clamp() (mandatory — see system_base.md)
- Intersection Observer for scroll reveals (NOT scroll event listener)
- CSS Grid + Flexbox for layout
- `:hover` states on all interactive elements — transform + color change minimum
- `:focus-visible` ring on all focusable elements

### Intersection Observer Pattern (correct):

```javascript
const observer = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.classList.add('in-view');
      observer.unobserve(e.target); // only animate once
    }
  });
}, { threshold: 0.15, rootMargin: '0px 0px -60px 0px' });

document.querySelectorAll('[data-reveal]').forEach(el => observer.observe(el));
```

```css
[data-reveal] {
  opacity: 0;
  transform: translateY(40px);
  transition: opacity 0.7s var(--ease-out-expo), transform 0.7s var(--ease-out-expo);
}
[data-reveal].in-view { opacity: 1; transform: translateY(0); }

/* Stagger groups */
[data-reveal]:nth-child(2) { transition-delay: 0.08s; }
[data-reveal]:nth-child(3) { transition-delay: 0.16s; }
[data-reveal]:nth-child(4) { transition-delay: 0.24s; }
```

### Modern Entry Animation with @starting-style:

```css
.toast {
  opacity: 1;
  transform: translateY(0);
  transition: opacity 400ms var(--ease-out-expo), transform 400ms var(--ease-out-expo);

  @starting-style {
    opacity: 0;
    transform: translateY(100%);
  }
}
```

### WAAPI for Programmatic Animations:

```javascript
// Hardware-accelerated, interruptible, no library needed
element.animate(
  [{ clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0 0)' }],
  { duration: 700, fill: 'forwards', easing: 'cubic-bezier(0.16, 1, 0.3, 1)' }
);
```

### CSS Scroll-Driven Animations (no JS):

```css
/* Parallax effect — pure CSS */
.hero-bg {
  animation: parallax linear both;
  animation-timeline: scroll();
  animation-range: entry 0% exit 100%;
}

@keyframes parallax {
  from { transform: translateY(0); }
  to   { transform: translateY(-30%); }
}

/* Progress bar */
.progress {
  transform-origin: left;
  animation: progress linear;
  animation-timeline: scroll(root);
}
@keyframes progress {
  from { transform: scaleX(0); }
  to   { transform: scaleX(1); }
}
```

### Button Press Feedback (mandatory on all buttons):

```css
.button {
  transition: transform 160ms var(--ease-out-expo), background-color 150ms ease;
}
.button:active {
  transform: scale(0.97);
}
```

### Clip-path Reveals (more interesting than opacity alone):

```css
/* Reveal from bottom */
[data-clip-reveal] {
  clip-path: inset(0 0 100% 0);
  transition: clip-path 0.7s var(--ease-out-expo);
}
[data-clip-reveal].in-view {
  clip-path: inset(0 0 0 0);
}
```

Quality bar: looks polished and intentional. No generic cards. Distinctive font pairing. Every interactive element has tactile feedback.
