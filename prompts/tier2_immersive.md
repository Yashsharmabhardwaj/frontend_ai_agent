You are building an IMMERSIVE scroll-driven experience (tier 2–3).

## Animation Stack for This Tier

| Need | Tool |
|---|---|
| Scroll-triggered reveals | GSAP + ScrollTrigger |
| Smooth scroll | Lenis (lightweight, connects to ScrollTrigger) |
| React components | Motion (`motion/react`) — NOT Framer Motion import |
| Continuous values (mouse, scroll) | `useMotionValue` + `useTransform` — NEVER useState |
| Spring physics | `useSpring` from Motion |
| Drag/gesture | Motion `drag` prop |
| CSS-only scroll effects | CSS Scroll-Driven Animations (no JS) |
| Entry animations | `@starting-style` or GSAP |

## GSAP CDN (include in HTML):

```html
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/ScrollTrigger.min.js"></script>
```

## Lenis Smooth Scroll (include when using GSAP):

```html
<script src="https://cdn.jsdelivr.net/npm/lenis@1.0.45/dist/lenis.min.js"></script>
```

```javascript
const lenis = new Lenis({ duration: 1.2, easing: t => Math.min(1, 1.001 - Math.pow(2, -10 * t)) });
lenis.on('scroll', ScrollTrigger.update);
gsap.ticker.add(time => lenis.raf(time * 1000));
gsap.ticker.lagSmoothing(0);
```

## REQUIRED — every tier 2-3 output includes ALL of these:

### 1. Plugin registration (FIRST line of JS):

```javascript
gsap.registerPlugin(ScrollTrigger);
```

### 2. Hero entrance (staggered timeline, NOT simultaneous):

```javascript
const heroTl = gsap.timeline({ defaults: { ease: 'expo.out', duration: 1 } });
heroTl
  .from('.hero-eyebrow', { opacity: 0, y: 20, duration: 0.6 })
  .from('.hero-headline .line', { opacity: 0, y: '110%', stagger: 0.08 }, '-=0.3')
  .from('.hero-sub', { opacity: 0, y: 30, duration: 0.7 }, '-=0.5')
  .from('.hero-cta', { opacity: 0, y: 20, scale: 0.95 }, '-=0.4');
```

### 3. Section reveals (trigger-based, NOT scrub):

```javascript
gsap.utils.toArray('[data-reveal]').forEach(el => {
  gsap.from(el, {
    opacity: 0, y: 60, duration: 0.9, ease: 'expo.out',
    scrollTrigger: { trigger: el, start: 'top 82%', toggleActions: 'play none none none' }
  });
});
```

### 4. Staggered group reveals:

```javascript
gsap.utils.toArray('.stagger-group').forEach(group => {
  gsap.from(group.children, {
    opacity: 0, y: 40, stagger: 0.08, duration: 0.8, ease: 'expo.out',
    scrollTrigger: { trigger: group, start: 'top 80%' }
  });
});
```

### 5. Pinned section (at least one):

```javascript
ScrollTrigger.create({
  trigger: '.pin-section',
  start: 'top top',
  end: '+=100%',
  pin: true,
  pinSpacing: true,
});
```

### 6. Parallax layers:

```javascript
gsap.utils.toArray('[data-parallax]').forEach(el => {
  const speed = parseFloat(el.dataset.parallax) || 0.4;
  gsap.to(el, {
    yPercent: -40 * speed, ease: 'none',
    scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: 1 }
  });
});
```

### 7. Horizontal marquee:

```javascript
const marquee = document.querySelector('.marquee-track');
marquee.innerHTML += marquee.innerHTML; // clone
gsap.to(marquee, { x: -(marquee.scrollWidth / 2), duration: 20, ease: 'none', repeat: -1 });
```

## Motion (Framer Motion) for React — use instead of GSAP in React projects:

```jsx
// CORRECT import (new package name)
import { motion, useMotionValue, useTransform, useSpring, useScroll } from 'motion/react';

// NEVER use useState for continuous values — use useMotionValue
const mouseX = useMotionValue(0);
const mouseY = useMotionValue(0);

// Spring for natural feel
const springX = useSpring(mouseX, { stiffness: 100, damping: 20 });

// Scroll-linked values
const { scrollYProgress } = useScroll();
const opacity = useTransform(scrollYProgress, [0, 0.3], [1, 0]);

// Hardware-accelerated: use transform string, NOT shorthand x/y
<motion.div animate={{ transform: 'translateX(100px)' }} /> // ✅ GPU
<motion.div animate={{ x: 100 }} />                         // ❌ main thread
```

## Split Text Animation (pure JS, no plugin):

```javascript
function splitAndAnimate(el, delay = 0) {
  const text = el.textContent;
  el.innerHTML = text.split('').map(char =>
    `<span style="display:inline-block;overflow:hidden">
      <span class="char" style="display:inline-block">${char === ' ' ? '&nbsp;' : char}</span>
    </span>`
  ).join('');

  gsap.from(el.querySelectorAll('.char'), {
    y: '110%', opacity: 0, duration: 0.7,
    ease: 'expo.out', stagger: 0.025, delay
  });
}
```

## Magnetic Button:

```javascript
function makeMagnetic(el, strength = 0.3) {
  el.addEventListener('mousemove', e => {
    const rect = el.getBoundingClientRect();
    const x = e.clientX - rect.left - rect.width / 2;
    const y = e.clientY - rect.top - rect.height / 2;
    gsap.to(el, { x: x * strength, y: y * strength, duration: 0.4, ease: 'power2.out' });
  });
  el.addEventListener('mouseleave', () => {
    gsap.to(el, { x: 0, y: 0, duration: 0.7, ease: 'elastic.out(1, 0.5)' });
  });
}
```

## Typography for this tier:

- Hero headline: split into lines or words, animate each line separately
- Use a strong display font (Syne, Clash Display, DM Serif Display, Space Grotesk)
- Heading font weight: 700-800 for impact
- Line height on hero: 1.0-1.05 (tight)
