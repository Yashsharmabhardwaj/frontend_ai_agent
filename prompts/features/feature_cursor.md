## CUSTOM CURSOR FEATURE — implement exactly to this spec

### HTML structure:
```html
<div class="cursor-dot" aria-hidden="true"></div>
<div class="cursor-ring" aria-hidden="true"></div>
```

### CSS:
```css
*, *::before, *::after { cursor: none; }

.cursor-dot {
  width: 6px; height: 6px; border-radius: 50%;
  background: var(--color-accent);
  position: fixed; top: 0; left: 0;
  pointer-events: none; z-index: 9999;
  mix-blend-mode: difference;
  transform: translate(-50%, -50%);
}
.cursor-ring {
  width: 36px; height: 36px;
  border: 1.5px solid var(--color-accent);
  border-radius: 50%;
  position: fixed; top: 0; left: 0;
  pointer-events: none; z-index: 9998;
  mix-blend-mode: difference;
  transform: translate(-50%, -50%);
  transition: width 0.3s, height 0.3s, border-color 0.3s;
}
.cursor-ring.hover { width: 60px; height: 60px; }
```

### JavaScript:
```javascript
const dot = document.querySelector('.cursor-dot');
const ring = document.querySelector('.cursor-ring');
let rx = 0, ry = 0;

window.addEventListener('mousemove', e => {
  gsap.to(dot, { x: e.clientX, y: e.clientY, duration: 0.1 });
  rx += (e.clientX - rx) * 0.12;
  ry += (e.clientY - ry) * 0.12;
});

// Hover state on links and buttons:
document.querySelectorAll('a, button, [data-cursor]').forEach(el => {
  el.addEventListener('mouseenter', () => ring.classList.add('hover'));
  el.addEventListener('mouseleave', () => ring.classList.remove('hover'));
});

// rAF for ring lerp:
function updateRing() {
  ring.style.transform = `translate(${rx - 18}px, ${ry - 18}px)`;
  requestAnimationFrame(updateRing);
}
updateRing();
```

### Mobile: hide cursor on touch devices
```css
@media (pointer: coarse) {
  .cursor-dot, .cursor-ring { display: none; }
  *, *::before, *::after { cursor: auto; }
}
```
