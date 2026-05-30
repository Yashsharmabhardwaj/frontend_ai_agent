# Animation Library — 200+ Techniques

Reference this library when choosing animations. Pick techniques that match the project's MOTION_INTENSITY dial and tier level.

## CATEGORY 1: ENTRY / REVEAL ANIMATIONS (25)

### 1.1 Fade Up
```css
.fade-up { opacity: 0; transform: translateY(40px); transition: all 0.7s var(--ease-out-expo); }
.fade-up.in-view { opacity: 1; transform: translateY(0); }
```

### 1.2 Fade Down
```css
.fade-down { opacity: 0; transform: translateY(-40px); transition: all 0.7s var(--ease-out-expo); }
.fade-down.in-view { opacity: 1; transform: translateY(0); }
```

### 1.3 Fade Left
```css
.fade-left { opacity: 0; transform: translateX(-60px); transition: all 0.8s var(--ease-out-expo); }
.fade-left.in-view { opacity: 1; transform: translateX(0); }
```

### 1.4 Fade Right
```css
.fade-right { opacity: 0; transform: translateX(60px); transition: all 0.8s var(--ease-out-expo); }
.fade-right.in-view { opacity: 1; transform: translateX(0); }
```

### 1.5 Scale In
```css
.scale-in { opacity: 0; transform: scale(0.9); transition: all 0.6s var(--ease-out-expo); }
.scale-in.in-view { opacity: 1; transform: scale(1); }
```

### 1.6 Scale Up (from below + scale)
```css
.scale-up { opacity: 0; transform: translateY(30px) scale(0.95); transition: all 0.7s var(--ease-spring); }
.scale-up.in-view { opacity: 1; transform: translateY(0) scale(1); }
```

### 1.7 Blur In
```css
.blur-in { opacity: 0; filter: blur(12px); transform: translateY(20px); transition: all 0.8s var(--ease-out-expo); }
.blur-in.in-view { opacity: 1; filter: blur(0); transform: translateY(0); }
```

### 1.8 Skew Reveal
```css
.skew-reveal { opacity: 0; transform: skewY(4deg) translateY(30px); transition: all 0.7s var(--ease-out-expo); }
.skew-reveal.in-view { opacity: 1; transform: skewY(0) translateY(0); }
```

### 1.9 Rotate In
```css
.rotate-in { opacity: 0; transform: rotate(-5deg) translateY(30px); transition: all 0.8s var(--ease-spring); }
.rotate-in.in-view { opacity: 1; transform: rotate(0) translateY(0); }
```

### 1.10 Clip Reveal (Bottom)
```css
.clip-bottom { clip-path: inset(100% 0 0 0); transition: clip-path 0.8s var(--ease-out-expo); }
.clip-bottom.in-view { clip-path: inset(0 0 0 0); }
```

### 1.11 Clip Reveal (Top)
```css
.clip-top { clip-path: inset(0 0 100% 0); transition: clip-path 0.8s var(--ease-out-expo); }
.clip-top.in-view { clip-path: inset(0 0 0 0); }
```

### 1.12 Clip Reveal (Left)
```css
.clip-left { clip-path: inset(0 100% 0 0); transition: clip-path 0.8s var(--ease-out-expo); }
.clip-left.in-view { clip-path: inset(0 0 0 0); }
```

### 1.13 Clip Reveal (Right)
```css
.clip-right { clip-path: inset(0 0 0 100%); transition: clip-path 0.8s var(--ease-out-expo); }
.clip-right.in-view { clip-path: inset(0 0 0 0); }
```

### 1.14 Clip Reveal (Circle)
```css
.clip-circle { clip-path: circle(0% at 50% 50%); transition: clip-path 1s var(--ease-out-expo); }
.clip-circle.in-view { clip-path: circle(100% at 50% 50%); }
```

### 1.15 Mask Reveal (Diagonal)
```css
.mask-diagonal { clip-path: polygon(0 0, 0 0, 0 100%, 0 100%); transition: clip-path 0.9s var(--ease-out-expo); }
.mask-diagonal.in-view { clip-path: polygon(0 0, 100% 0, 100% 100%, 0 100%); }
```

### 1.16 3D Flip In (X-axis)
```css
.flip-x { opacity: 0; transform: perspective(800px) rotateX(90deg); transition: all 0.8s var(--ease-out-expo); }
.flip-x.in-view { opacity: 1; transform: perspective(800px) rotateX(0); }
```

### 1.17 3D Flip In (Y-axis)
```css
.flip-y { opacity: 0; transform: perspective(800px) rotateY(-90deg); transition: all 0.8s var(--ease-out-expo); }
.flip-y.in-view { opacity: 1; transform: perspective(800px) rotateY(0); }
```

### 1.18 Bounce In
```css
.bounce-in { opacity: 0; transform: translateY(60px); transition: opacity 0.5s ease, transform 0.7s var(--ease-spring); }
.bounce-in.in-view { opacity: 1; transform: translateY(0); }
```

### 1.19 Elastic Scale
```css
.elastic-scale { opacity: 0; transform: scale(0.5); transition: opacity 0.4s ease, transform 0.8s cubic-bezier(0.34, 1.56, 0.64, 1); }
.elastic-scale.in-view { opacity: 1; transform: scale(1); }
```

### 1.20 Stagger Children (GSAP)
```javascript
gsap.from('.stagger-group > *', { opacity: 0, y: 40, stagger: 0.08, duration: 0.8, ease: 'expo.out',
  scrollTrigger: { trigger: '.stagger-group', start: 'top 80%' } });
```

### 1.21 Stagger Grid (left-to-right, top-to-bottom)
```javascript
gsap.from('.grid-item', { opacity: 0, scale: 0.9, stagger: { amount: 0.6, grid: 'auto', from: 'start' },
  duration: 0.7, ease: 'expo.out', scrollTrigger: { trigger: '.grid', start: 'top 80%' } });
```

### 1.22 Counter Reveal (number counting up)
```javascript
function animateCounter(el, target, duration = 2000) {
  let start = 0; const startTime = performance.now();
  function update(now) { const progress = Math.min((now - startTime) / duration, 1);
    el.textContent = Math.floor(progress * target);
    if (progress < 1) requestAnimationFrame(update); }
  requestAnimationFrame(update);
}
```

### 1.23 @starting-style Entry (modern CSS, no JS)
```css
.element { opacity: 1; transform: translateY(0); transition: opacity 0.5s ease, transform 0.5s var(--ease-out-expo);
  @starting-style { opacity: 0; transform: translateY(30px); } }
```

### 1.24 WAAPI Reveal (programmatic, hardware-accelerated)
```javascript
element.animate([{ opacity: 0, transform: 'translateY(40px)' }, { opacity: 1, transform: 'translateY(0)' }],
  { duration: 700, fill: 'forwards', easing: 'cubic-bezier(0.16, 1, 0.3, 1)' });
```

### 1.25 Variable Font Weight Reveal
```css
@keyframes weight-reveal { from { font-variation-settings: 'wght' 100; opacity: 0; } to { font-variation-settings: 'wght' 800; opacity: 1; } }
.weight-reveal { animation: weight-reveal 1.2s var(--ease-out-expo) forwards; }
```

## CATEGORY 2: TEXT ANIMATIONS (20)

### 2.1 Split Text Char-by-Char
```javascript
function splitChars(el) { el.innerHTML = el.textContent.split('').map(c => `<span class="char" style="display:inline-block">${c === ' ' ? '&nbsp;' : c}</span>`).join('');
  gsap.from(el.querySelectorAll('.char'), { y: '110%', opacity: 0, duration: 0.6, ease: 'expo.out', stagger: 0.02 }); }
```

### 2.2 Split Text Word-by-Word
```javascript
function splitWords(el) { el.innerHTML = el.textContent.split(' ').map(w => `<span class="word" style="display:inline-block;margin-right:0.25em">${w}</span>`).join('');
  gsap.from(el.querySelectorAll('.word'), { y: '100%', opacity: 0, duration: 0.7, ease: 'expo.out', stagger: 0.05 }); }
```

### 2.3 Split Text Line-by-Line
```javascript
function splitLines(el) { const lines = el.innerHTML.split('<br>');
  el.innerHTML = lines.map(l => `<span class="line-wrap" style="display:block;overflow:hidden"><span class="line" style="display:block">${l}</span></span>`).join('');
  gsap.from(el.querySelectorAll('.line'), { y: '100%', duration: 0.8, ease: 'expo.out', stagger: 0.1 }); }
```

### 2.4 Typewriter Effect
```javascript
function typewriter(el, speed = 50) { const text = el.textContent; el.textContent = ''; let i = 0;
  function type() { if (i < text.length) { el.textContent += text[i]; i++; setTimeout(type, speed); } }
  type(); }
```

### 2.5 Text Scramble (random chars → resolve)
```javascript
function scramble(el, duration = 1500) { const target = el.textContent; const chars = '!@#$%^&*()_+-=[]{}|;:,.<>?';
  let frame = 0; const totalFrames = duration / 30;
  function update() { el.textContent = target.split('').map((c, i) => frame / totalFrames > i / target.length ? c : chars[Math.floor(Math.random() * chars.length)]).join('');
    frame++; if (frame < totalFrames) requestAnimationFrame(update); else el.textContent = target; }
  update(); }
```

### 2.6 Infinite Marquee (horizontal)
```javascript
const track = document.querySelector('.marquee-track'); track.innerHTML += track.innerHTML;
gsap.to(track, { x: -(track.scrollWidth / 2), duration: 20, ease: 'none', repeat: -1 });
```

### 2.7 Marquee with Gradient Mask
```css
.marquee { overflow: hidden; mask-image: linear-gradient(90deg, transparent, black 10%, black 90%, transparent); -webkit-mask-image: linear-gradient(90deg, transparent, black 10%, black 90%, transparent); }
```

### 2.8 Vertical Marquee
```javascript
const track = document.querySelector('.v-marquee'); track.innerHTML += track.innerHTML;
gsap.to(track, { y: -(track.scrollHeight / 2), duration: 15, ease: 'none', repeat: -1 });
```

### 2.9 Color Sweep Across Text
```css
@keyframes color-sweep { from { background-position: -200% 0; } to { background-position: 200% 0; } }
.color-sweep { background: linear-gradient(90deg, var(--color-text) 40%, var(--color-accent) 50%, var(--color-text) 60%);
  background-size: 200% 100%; -webkit-background-clip: text; -webkit-text-fill-color: transparent; animation: color-sweep 3s ease-in-out infinite; }
```

### 2.10 Outline Text → Fill on Hover
```css
.outline-text { -webkit-text-stroke: 1.5px var(--color-text); -webkit-text-fill-color: transparent; transition: -webkit-text-fill-color 0.4s var(--ease-out-expo); }
.outline-text:hover { -webkit-text-fill-color: var(--color-text); }
```

### 2.11 Underline Grow (left to right)
```css
.underline-grow { position: relative; } .underline-grow::after { content: ''; position: absolute; bottom: -2px; left: 0; width: 0; height: 2px; background: var(--color-accent); transition: width 0.4s var(--ease-out-expo); }
.underline-grow:hover::after { width: 100%; }
```

### 2.12 Underline Grow (center out)
```css
.underline-center::after { content: ''; position: absolute; bottom: -2px; left: 50%; width: 0; height: 2px; background: var(--color-accent); transition: all 0.4s var(--ease-out-expo); transform: translateX(-50%); }
.underline-center:hover::after { width: 100%; }
```

### 2.13 Glitch Text (CSS)
```css
.glitch { position: relative; } .glitch::before, .glitch::after { content: attr(data-text); position: absolute; inset: 0; }
.glitch::before { animation: glitch-1 3s infinite; color: var(--color-accent); }
.glitch::after { animation: glitch-2 3s infinite 0.1s; }
@keyframes glitch-1 { 0%,100% { clip-path: inset(0 0 95% 0); transform: translate(-3px); } 20% { clip-path: inset(30% 0 50% 0); transform: translate(3px); } }
@keyframes glitch-2 { 0%,100% { clip-path: inset(50% 0 30% 0); transform: translate(2px); } 50% { clip-path: inset(10% 0 80% 0); transform: translate(-2px); } }
```

### 2.14 3D Text Shadow (depth)
```css
.text-3d { text-shadow: 1px 1px 0 var(--color-accent), 2px 2px 0 var(--color-accent), 3px 3px 0 var(--color-accent), 4px 4px 0 rgba(0,0,0,0.1); }
```

### 2.15 Highlight Marker Effect
```css
.highlight { background: linear-gradient(120deg, color-mix(in srgb, var(--color-accent) 20%, transparent) 0%, color-mix(in srgb, var(--color-accent) 20%, transparent) 100%);
  background-repeat: no-repeat; background-size: 0% 100%; background-position: 0 88%; transition: background-size 0.5s var(--ease-out-expo); }
.highlight.in-view { background-size: 100% 100%; }
```

### 2.16 Rotating Words (cycle through list)
```css
.rotating-words { display: inline-block; overflow: hidden; height: 1.2em; vertical-align: bottom; }
.rotating-words span { display: block; animation: rotate-words 8s infinite; }
@keyframes rotate-words { 0%,20% { transform: translateY(0); } 25%,45% { transform: translateY(-100%); } 50%,70% { transform: translateY(-200%); } 75%,95% { transform: translateY(-300%); } 100% { transform: translateY(-400%); } }
```

### 2.17 Cursor Blink (for typewriter)
```css
.cursor-blink::after { content: '|'; animation: blink 1s step-end infinite; color: var(--color-accent); }
@keyframes blink { 0%,100% { opacity: 1; } 50% { opacity: 0; } }
```

### 2.18 Text Reveal Behind Mask (wipe)
```css
.text-wipe { position: relative; overflow: hidden; }
.text-wipe::after { content: ''; position: absolute; inset: 0; background: var(--color-bg); transform: translateX(0); transition: transform 0.8s var(--ease-out-expo); }
.text-wipe.in-view::after { transform: translateX(101%); }
```

### 2.19 Gradient Text Shift (animated hue)
```css
@keyframes hue-shift { from { filter: hue-rotate(0deg); } to { filter: hue-rotate(360deg); } }
.hue-text { background: linear-gradient(90deg, var(--color-accent), var(--color-accent-2)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; animation: hue-shift 8s linear infinite; }
```

### 2.20 Letter Spacing Expand on Scroll
```javascript
gsap.to('.expand-text', { letterSpacing: '0.3em', ease: 'none', scrollTrigger: { trigger: '.expand-text', start: 'top 80%', end: 'top 30%', scrub: 1 } });
```

## CATEGORY 3: HOVER EFFECTS (25)

### 3.1 Lift + Shadow
```css
.hover-lift { transition: transform 0.3s var(--ease-out-expo), box-shadow 0.3s ease; }
.hover-lift:hover { transform: translateY(-4px); box-shadow: 0 12px 40px rgba(0,0,0,0.15); }
```

### 3.2 Scale
```css
.hover-scale { transition: transform 0.3s var(--ease-out-expo); } .hover-scale:hover { transform: scale(1.03); }
```

### 3.3 Glow (accent box-shadow)
```css
.hover-glow { transition: box-shadow 0.3s ease; } .hover-glow:hover { box-shadow: 0 0 30px color-mix(in srgb, var(--color-accent) 30%, transparent); }
```

### 3.4 Border Color Shift
```css
.hover-border { border: 1px solid var(--color-border); transition: border-color 0.3s ease; } .hover-border:hover { border-color: var(--color-accent); }
```

### 3.5 Background Fill (left to right)
```css
.hover-fill { position: relative; overflow: hidden; z-index: 1; }
.hover-fill::before { content: ''; position: absolute; inset: 0; background: var(--color-accent); transform: scaleX(0); transform-origin: left; transition: transform 0.4s var(--ease-out-expo); z-index: -1; }
.hover-fill:hover::before { transform: scaleX(1); }
```

### 3.6 Image Zoom in Card
```css
.card-img { overflow: hidden; } .card-img img { transition: transform 0.6s var(--ease-out-expo); } .card-img:hover img { transform: scale(1.08); }
```

### 3.7 3D Tilt (mouse position)
```javascript
function tilt(el, maxDeg = 8) { el.addEventListener('mousemove', e => { const rect = el.getBoundingClientRect();
  const x = (e.clientX - rect.left) / rect.width - 0.5; const y = (e.clientY - rect.top) / rect.height - 0.5;
  el.style.transform = `perspective(600px) rotateY(${x * maxDeg}deg) rotateX(${-y * maxDeg}deg)`; });
  el.addEventListener('mouseleave', () => { el.style.transform = 'perspective(600px) rotateY(0) rotateX(0)'; }); }
```

### 3.8 Magnetic Pull (element follows cursor)
```javascript
function magnetic(el, strength = 0.3) { el.addEventListener('mousemove', e => { const rect = el.getBoundingClientRect();
  const x = e.clientX - rect.left - rect.width/2; const y = e.clientY - rect.top - rect.height/2;
  gsap.to(el, { x: x*strength, y: y*strength, duration: 0.4, ease: 'power2.out' }); });
  el.addEventListener('mouseleave', () => gsap.to(el, { x: 0, y: 0, duration: 0.7, ease: 'elastic.out(1,0.5)' })); }
```

### 3.9 Spotlight (radial gradient follows cursor)
```javascript
el.addEventListener('mousemove', e => { const rect = el.getBoundingClientRect();
  const x = ((e.clientX - rect.left) / rect.width) * 100; const y = ((e.clientY - rect.top) / rect.height) * 100;
  el.style.background = `radial-gradient(circle at ${x}% ${y}%, color-mix(in srgb, var(--color-accent) 8%, transparent), transparent 60%)`; });
```

### 3.10 Text Reveal on Hover (hidden → visible)
```css
.reveal-text .hidden { opacity: 0; transform: translateY(10px); transition: all 0.3s var(--ease-out-expo); }
.reveal-text:hover .hidden { opacity: 1; transform: translateY(0); }
```

### 3.11 Icon Rotation
```css
.hover-rotate .icon { transition: transform 0.4s var(--ease-spring); } .hover-rotate:hover .icon { transform: rotate(90deg); }
```

### 3.12 Arrow Slide (→ moves right on hover)
```css
.hover-arrow .arrow { transition: transform 0.3s var(--ease-out-expo); } .hover-arrow:hover .arrow { transform: translateX(6px); }
```

### 3.13 Shutter Effect (image splits)
```css
.shutter { position: relative; overflow: hidden; }
.shutter::before, .shutter::after { content: ''; position: absolute; inset: 0; background: var(--color-bg); transition: transform 0.5s var(--ease-out-expo); }
.shutter::before { transform: translateY(-100%); } .shutter::after { transform: translateY(100%); }
.shutter:hover::before { transform: translateY(-50%); } .shutter:hover::after { transform: translateY(50%); }
```

### 3.14 Color Invert
```css
.hover-invert { transition: background 0.3s ease, color 0.3s ease; background: transparent; color: var(--color-text); border: 1px solid var(--color-text); }
.hover-invert:hover { background: var(--color-text); color: var(--color-bg); }
```

### 3.15 Underline Slide (from left)
```css
.slide-underline { position: relative; } .slide-underline::after { content: ''; position: absolute; bottom: 0; left: 0; width: 100%; height: 2px; background: var(--color-accent); transform: scaleX(0); transform-origin: right; transition: transform 0.4s var(--ease-out-expo); }
.slide-underline:hover::after { transform: scaleX(1); transform-origin: left; }
```

### 3.16 Blur Background on Hover
```css
.hover-blur-bg { transition: backdrop-filter 0.3s ease; } .hover-blur-bg:hover { backdrop-filter: blur(8px); }
```

### 3.17 Gradient Border on Hover
```css
.gradient-border { border: 2px solid transparent; background-clip: padding-box; transition: border-color 0.3s ease; }
.gradient-border:hover { border-image: linear-gradient(135deg, var(--color-accent), var(--color-accent-2)) 1; }
```

### 3.18 Parallax Depth on Hover (layers move)
```javascript
function parallaxHover(container) { const layers = container.querySelectorAll('[data-depth]');
  container.addEventListener('mousemove', e => { const rect = container.getBoundingClientRect();
    const x = (e.clientX - rect.left) / rect.width - 0.5; const y = (e.clientY - rect.top) / rect.height - 0.5;
    layers.forEach(l => { const d = l.dataset.depth || 1; l.style.transform = `translate(${x*d*20}px, ${y*d*20}px)`; }); }); }
```

### 3.19 Morph Shape on Hover (border-radius)
```css
.morph-shape { border-radius: 30% 70% 70% 30% / 30% 30% 70% 70%; transition: border-radius 0.6s var(--ease-out-expo); }
.morph-shape:hover { border-radius: 50%; }
```

### 3.20 Noise Grain on Hover
```css
.hover-grain:hover::after { content: ''; position: absolute; inset: 0; background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  opacity: 0.05; mix-blend-mode: overlay; pointer-events: none; }
```

### 3.21-3.25 Quick Hover Patterns
```css
/* 3.21 Opacity dim */ .hover-dim { transition: opacity 0.2s; } .hover-dim:hover { opacity: 0.7; }
/* 3.22 Saturate on hover */ .hover-saturate img { filter: grayscale(1); transition: filter 0.4s; } .hover-saturate:hover img { filter: grayscale(0); }
/* 3.23 Rotate subtle */ .hover-tilt { transition: transform 0.3s; } .hover-tilt:hover { transform: rotate(2deg); }
/* 3.24 Translate + rotate combo */ .hover-combo { transition: transform 0.4s var(--ease-spring); } .hover-combo:hover { transform: translateY(-4px) rotate(-1deg); }
/* 3.25 Ring pulse */ .hover-ring { box-shadow: 0 0 0 0 var(--color-accent); transition: box-shadow 0.3s; } .hover-ring:hover { box-shadow: 0 0 0 4px color-mix(in srgb, var(--color-accent) 30%, transparent); }
```

## CATEGORY 4: SCROLL-DRIVEN EFFECTS (20)

### 4.1 Scroll Progress Bar
```css
.scroll-progress { position: fixed; top: 0; left: 0; height: 3px; background: var(--color-accent); transform-origin: left; animation: progress linear; animation-timeline: scroll(root); z-index: 9999; }
@keyframes progress { from { transform: scaleX(0); } to { transform: scaleX(1); } }
```

### 4.2 Parallax (CSS Scroll-Driven)
```css
.parallax-layer { animation: parallax linear both; animation-timeline: scroll(); animation-range: entry 0% exit 100%; }
@keyframes parallax { from { transform: translateY(0); } to { transform: translateY(-20%); } }
```

### 4.3 Hero Fade on Scroll
```javascript
gsap.to('.hero', { opacity: 0, y: -50, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: 1 } });
```

### 4.4 Pinned Section
```javascript
ScrollTrigger.create({ trigger: '.pin', start: 'top top', end: '+=200%', pin: true, pinSpacing: true });
```

### 4.5 Horizontal Scroll Section
```javascript
const track = document.querySelector('.h-scroll-track');
gsap.to(track, { x: () => -(track.scrollWidth - window.innerWidth), ease: 'none',
  scrollTrigger: { trigger: '.h-scroll', start: 'top top', end: () => `+=${track.scrollWidth}`, scrub: 1, pin: true } });
```

### 4.6 Sticky Stacked Cards
```javascript
gsap.utils.toArray('.stack-card').forEach((card, i) => { ScrollTrigger.create({ trigger: card, start: `top-=${i * 40} top`,
  end: 'bottom top', pin: true, pinSpacing: false }); card.style.zIndex = i; });
```

### 4.7 Image Scale on Scroll
```javascript
gsap.from('.scroll-img', { scale: 0.8, ease: 'none', scrollTrigger: { trigger: '.scroll-img', start: 'top bottom', end: 'top center', scrub: 1 } });
```

### 4.8 Text Reveal Line-by-Line on Scroll
```javascript
gsap.utils.toArray('.reveal-line').forEach(line => { gsap.from(line, { opacity: 0, y: 20, duration: 0.6, ease: 'expo.out',
  scrollTrigger: { trigger: line, start: 'top 90%' } }); });
```

### 4.9 Background Color Change on Scroll
```javascript
gsap.utils.toArray('[data-bg]').forEach(section => { gsap.to('body', { backgroundColor: section.dataset.bg, ease: 'none',
  scrollTrigger: { trigger: section, start: 'top center', end: 'bottom center', scrub: 1 } }); });
```

### 4.10 Scroll-Driven Rotation
```css
.scroll-rotate { animation: rotate360 linear both; animation-timeline: scroll(); }
@keyframes rotate360 { to { transform: rotate(360deg); } }
```

### 4.11-4.20 More Scroll Patterns
```javascript
// 4.11 Counter on scroll
gsap.from('.counter', { textContent: 0, duration: 2, ease: 'power1.out', snap: { textContent: 1 }, scrollTrigger: { trigger: '.counter', start: 'top 80%' } });

// 4.12 Draw SVG path on scroll
gsap.from('.svg-path', { strokeDashoffset: 1000, ease: 'none', scrollTrigger: { trigger: '.svg-section', start: 'top center', end: 'bottom center', scrub: 1 } });

// 4.13 Zoom into image on scroll
gsap.to('.zoom-img', { scale: 1.5, ease: 'none', scrollTrigger: { trigger: '.zoom-section', start: 'top top', end: 'bottom top', scrub: 1 } });

// 4.14 Opacity fade sections (one visible at a time)
gsap.utils.toArray('.fade-section').forEach(s => { gsap.fromTo(s, { opacity: 0 }, { opacity: 1, scrollTrigger: { trigger: s, start: 'top center', end: 'center center', scrub: 1 } }); });

// 4.15 Scroll-driven width expansion
gsap.from('.expand-bar', { width: 0, ease: 'none', scrollTrigger: { trigger: '.expand-bar', start: 'top 80%', end: 'top 40%', scrub: 1 } });

// 4.16 Perspective tilt on scroll
gsap.to('.tilt-card', { rotateX: 15, rotateY: -10, ease: 'none', scrollTrigger: { trigger: '.tilt-card', start: 'top bottom', end: 'top top', scrub: 1 } });

// 4.17 Blur on scroll (hero blurs as you scroll away)
gsap.to('.hero-content', { filter: 'blur(10px)', opacity: 0, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: '50% top', scrub: 1 } });

// 4.18 Scroll snap sections
// CSS: scroll-snap-type: y mandatory; .section { scroll-snap-align: start; height: 100dvh; }

// 4.19 Reveal grid items as you scroll
gsap.utils.toArray('.grid-item').forEach((item, i) => { gsap.from(item, { opacity: 0, y: 60, delay: (i % 3) * 0.1, scrollTrigger: { trigger: item, start: 'top 85%' } }); });

// 4.20 Scroll velocity-based skew
let skewSetter = gsap.quickTo('.skew-el', 'skewY', { duration: 0.3 });
ScrollTrigger.create({ onUpdate: self => skewSetter(self.getVelocity() / -300) });
```

## CATEGORY 5: BUTTON & CLICK EFFECTS (15)

### 5.1 Scale Press
```css
.btn:active { transform: scale(0.97); }
```

### 5.2 Ripple Effect
```javascript
function ripple(btn) { btn.addEventListener('click', e => { const circle = document.createElement('span');
  const d = Math.max(btn.clientWidth, btn.clientHeight); circle.style.cssText = `width:${d}px;height:${d}px;left:${e.clientX-btn.offsetLeft-d/2}px;top:${e.clientY-btn.offsetTop-d/2}px;position:absolute;border-radius:50%;background:rgba(255,255,255,0.3);transform:scale(0);animation:ripple 0.6s linear;pointer-events:none`;
  btn.appendChild(circle); setTimeout(() => circle.remove(), 600); }); }
// @keyframes ripple { to { transform: scale(4); opacity: 0; } }
```

### 5.3 Button Morph (text → spinner → check)
```css
.btn-morph { transition: width 0.3s var(--ease-out-expo), border-radius 0.3s; }
.btn-morph.loading { width: 48px; border-radius: 50%; pointer-events: none; }
.btn-morph.success { width: 48px; border-radius: 50%; background: var(--color-success); }
```

### 5.4 Hold-to-Confirm
```css
.hold-btn { position: relative; overflow: hidden; }
.hold-btn::after { content: ''; position: absolute; inset: 0; background: var(--color-accent); clip-path: inset(0 100% 0 0); transition: clip-path 0.2s ease-out; }
.hold-btn:active::after { clip-path: inset(0 0 0 0); transition: clip-path 2s linear; }
```

### 5.5 Bounce on Click
```javascript
function bounceClick(el) { el.addEventListener('click', () => { gsap.fromTo(el, { scale: 0.95 }, { scale: 1, duration: 0.5, ease: 'elastic.out(1, 0.4)' }); }); }
```

### 5.6 Shake on Error
```css
@keyframes shake { 0%,100% { transform: translateX(0); } 20%,60% { transform: translateX(-6px); } 40%,80% { transform: translateX(6px); } }
.shake { animation: shake 0.4s ease; }
```

### 5.7 Confetti Burst
```javascript
function confetti(x, y, count = 30) { for (let i = 0; i < count; i++) { const el = document.createElement('div');
  el.style.cssText = `position:fixed;left:${x}px;top:${y}px;width:8px;height:8px;background:hsl(${Math.random()*360},80%,60%);border-radius:50%;pointer-events:none;z-index:9999`;
  document.body.appendChild(el); gsap.to(el, { x: (Math.random()-0.5)*200, y: (Math.random()-0.5)*200 - 100, opacity: 0, duration: 0.8 + Math.random()*0.4, ease: 'power2.out', onComplete: () => el.remove() }); } }
```

### 5.8 Toggle Switch (smooth)
```css
.toggle-track { width: 48px; height: 26px; border-radius: 13px; background: var(--color-border); transition: background 0.2s; position: relative; }
.toggle-track.active { background: var(--color-accent); }
.toggle-thumb { width: 22px; height: 22px; border-radius: 50%; background: white; position: absolute; top: 2px; left: 2px; transition: transform 0.3s var(--ease-spring); }
.toggle-track.active .toggle-thumb { transform: translateX(22px); }
```

### 5.9-5.15 Quick Button Patterns
```css
/* 5.9 Slide background */ .btn-slide { background: linear-gradient(90deg, var(--color-accent) 50%, transparent 50%); background-size: 200% 100%; background-position: right; transition: background-position 0.4s; } .btn-slide:hover { background-position: left; }
/* 5.10 Border draw */ .btn-draw { border: 2px solid transparent; background-image: linear-gradient(var(--color-bg), var(--color-bg)), linear-gradient(var(--color-accent), var(--color-accent)); background-origin: border-box; background-clip: padding-box, border-box; }
/* 5.11 Text slide up on hover */ .btn-text-slide { overflow: hidden; } .btn-text-slide span { display: block; transition: transform 0.3s var(--ease-out-expo); } .btn-text-slide:hover span { transform: translateY(-100%); }
/* 5.12 Icon arrow slide */ .btn-arrow .icon { transition: transform 0.3s; } .btn-arrow:hover .icon { transform: translateX(4px); }
/* 5.13 Pulse ring */ @keyframes pulse-ring { 0% { box-shadow: 0 0 0 0 var(--color-accent); } 100% { box-shadow: 0 0 0 12px transparent; } } .btn-pulse:hover { animation: pulse-ring 1s infinite; }
/* 5.14 Gradient shift */ .btn-gradient { background: linear-gradient(135deg, var(--color-accent), var(--color-accent-2)); background-size: 200% 200%; transition: background-position 0.5s; } .btn-gradient:hover { background-position: 100% 100%; }
/* 5.15 Neon glow */ .btn-neon { box-shadow: 0 0 5px var(--color-accent), 0 0 20px color-mix(in srgb, var(--color-accent) 30%, transparent); transition: box-shadow 0.3s; } .btn-neon:hover { box-shadow: 0 0 10px var(--color-accent), 0 0 40px color-mix(in srgb, var(--color-accent) 50%, transparent); }
```

## CATEGORY 6: BACKGROUND EFFECTS (15)

### 6.1 Gradient Mesh (animated)
```css
.gradient-mesh { background: radial-gradient(at 20% 30%, var(--color-accent) 0%, transparent 50%), radial-gradient(at 80% 70%, var(--color-accent-2) 0%, transparent 50%), var(--color-bg); animation: mesh-move 15s ease-in-out infinite alternate; }
@keyframes mesh-move { to { background-position: 60% 40%, 20% 60%; } }
```

### 6.2 Noise Grain Overlay
```css
.grain::after { content: ''; position: fixed; inset: 0; background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.7' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  opacity: 0.03; pointer-events: none; z-index: 9998; mix-blend-mode: overlay; }
```

### 6.3 Animated Grid Lines
```css
.grid-bg { background-image: linear-gradient(var(--color-border) 1px, transparent 1px), linear-gradient(90deg, var(--color-border) 1px, transparent 1px); background-size: 60px 60px; animation: grid-scroll 20s linear infinite; }
@keyframes grid-scroll { to { background-position: 60px 60px; } }
```

### 6.4 Floating Blobs
```css
.blob { position: absolute; border-radius: 50%; filter: blur(60px); opacity: 0.15; animation: float 8s ease-in-out infinite alternate; }
@keyframes float { from { transform: translate(0, 0) scale(1); } to { transform: translate(30px, -20px) scale(1.1); } }
```

### 6.5 Aurora Effect
```css
.aurora { background: linear-gradient(135deg, oklch(0.3 0.1 200), oklch(0.2 0.08 280), oklch(0.15 0.05 320)); background-size: 400% 400%; animation: aurora 12s ease infinite; }
@keyframes aurora { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
```

### 6.6 Dot Grid (reactive to mouse)
```javascript
// Canvas dot grid that brightens near cursor
const dots = []; const spacing = 30; const canvas = document.querySelector('.dot-canvas');
const ctx = canvas.getContext('2d'); let mx = 0, my = 0;
canvas.addEventListener('mousemove', e => { mx = e.offsetX; my = e.offsetY; });
function drawDots() { ctx.clearRect(0, 0, canvas.width, canvas.height);
  for (let x = 0; x < canvas.width; x += spacing) { for (let y = 0; y < canvas.height; y += spacing) {
    const dist = Math.hypot(x - mx, y - my); const alpha = Math.max(0.05, 1 - dist / 200);
    ctx.fillStyle = `rgba(255,255,255,${alpha * 0.3})`; ctx.beginPath(); ctx.arc(x, y, 1.5, 0, Math.PI * 2); ctx.fill(); } }
  requestAnimationFrame(drawDots); } drawDots();
```

### 6.7 Animated SVG Waves
```html
<svg class="waves" viewBox="0 0 1440 100" preserveAspectRatio="none"><path d="M0,50 C360,100 720,0 1080,50 C1260,75 1440,50 1440,50 L1440,100 L0,100 Z" fill="var(--color-bg-2)"><animate attributeName="d" dur="8s" repeatCount="indefinite" values="M0,50 C360,100 720,0 1080,50 C1260,75 1440,50 1440,50 L1440,100 L0,100 Z;M0,60 C360,20 720,80 1080,40 C1260,60 1440,50 1440,50 L1440,100 L0,100 Z;M0,50 C360,100 720,0 1080,50 C1260,75 1440,50 1440,50 L1440,100 L0,100 Z"/></path></svg>
```

### 6.8 Scanlines
```css
.scanlines::after { content: ''; position: fixed; inset: 0; background: repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,0,0,0.03) 2px, rgba(0,0,0,0.03) 4px); pointer-events: none; z-index: 9997; }
```

### 6.9 Vignette
```css
.vignette::after { content: ''; position: fixed; inset: 0; background: radial-gradient(ellipse at center, transparent 60%, rgba(0,0,0,0.4) 100%); pointer-events: none; z-index: 1; }
```

### 6.10-6.15 Quick Background Patterns
```css
/* 6.10 Diagonal stripes */ .stripes { background: repeating-linear-gradient(45deg, transparent, transparent 10px, color-mix(in srgb, var(--color-accent) 5%, transparent) 10px, color-mix(in srgb, var(--color-accent) 5%, transparent) 20px); }
/* 6.11 Radial pulse */ @keyframes radial-pulse { 0%,100% { opacity: 0.1; transform: scale(1); } 50% { opacity: 0.2; transform: scale(1.05); } } .radial-bg { background: radial-gradient(circle at 50% 50%, var(--color-accent), transparent 70%); animation: radial-pulse 4s ease infinite; }
/* 6.12 Moving gradient border */ .gradient-border-anim { border: 2px solid; border-image: linear-gradient(var(--angle, 0deg), var(--color-accent), var(--color-accent-2)) 1; animation: border-rotate 4s linear infinite; } @keyframes border-rotate { to { --angle: 360deg; } }
/* 6.13 Starfield (CSS) */ .stars { background: radial-gradient(1px 1px at 20px 30px, white, transparent), radial-gradient(1px 1px at 40px 70px, white, transparent), radial-gradient(1px 1px at 90px 40px, white, transparent); background-size: 200px 200px; animation: stars-move 100s linear infinite; } @keyframes stars-move { to { background-position: 200px 200px; } }
/* 6.14 Gradient spotlight follow */ .spotlight { background: radial-gradient(circle at var(--mx, 50%) var(--my, 50%), color-mix(in srgb, var(--color-accent) 10%, transparent), transparent 40%); }
/* 6.15 Animated border glow */ @keyframes glow-pulse { 0%,100% { box-shadow: 0 0 20px color-mix(in srgb, var(--color-accent) 20%, transparent); } 50% { box-shadow: 0 0 40px color-mix(in srgb, var(--color-accent) 40%, transparent); } } .glow-border { animation: glow-pulse 3s ease infinite; }
```

## CATEGORY 7: PAGE TRANSITIONS (10)

### 7.1 Fade
```javascript
// View Transitions API (modern browsers)
document.startViewTransition(() => { /* update DOM */ });
// CSS: ::view-transition-old(root) { animation: fade-out 0.3s; } ::view-transition-new(root) { animation: fade-in 0.3s; }
```

### 7.2 Slide Push
```css
@keyframes slide-out { to { transform: translateX(-100%); } }
@keyframes slide-in { from { transform: translateX(100%); } }
::view-transition-old(root) { animation: slide-out 0.4s var(--ease-out-expo); }
::view-transition-new(root) { animation: slide-in 0.4s var(--ease-out-expo); }
```

### 7.3 Curtain Wipe
```css
.page-transition { position: fixed; inset: 0; background: var(--color-accent); z-index: 9999; transform: scaleY(0); transform-origin: bottom; }
.page-transition.active { animation: curtain 0.8s var(--ease-in-out) forwards; }
@keyframes curtain { 0% { transform: scaleY(0); transform-origin: bottom; } 50% { transform: scaleY(1); transform-origin: bottom; } 50.1% { transform-origin: top; } 100% { transform: scaleY(0); transform-origin: top; } }
```

### 7.4 Circle Mask Reveal
```css
.mask-transition { clip-path: circle(0% at 50% 50%); transition: clip-path 0.8s var(--ease-out-expo); }
.mask-transition.active { clip-path: circle(150% at 50% 50%); }
```

### 7.5-7.10 Quick Page Transitions
```css
/* 7.5 Scale + fade */ ::view-transition-old(root) { animation: 0.3s ease both scale-fade-out; } @keyframes scale-fade-out { to { opacity: 0; transform: scale(0.95); } }
/* 7.6 Blur transition */ ::view-transition-old(root) { animation: 0.3s ease both blur-out; } @keyframes blur-out { to { opacity: 0; filter: blur(10px); } }
/* 7.7 Diagonal wipe */ .diag-wipe { clip-path: polygon(0 0, 0 0, 0 100%, 0 100%); transition: clip-path 0.6s var(--ease-out-expo); } .diag-wipe.active { clip-path: polygon(0 0, 100% 0, 100% 100%, 0 100%); }
/* 7.8 Stretch */ @keyframes stretch-in { from { transform: scaleX(0); } to { transform: scaleX(1); } }
/* 7.9 Pixelate (canvas) — render page to canvas, pixelate, dissolve */
/* 7.10 Morph shared element — use View Transitions API with view-transition-name on shared elements */
```

## CATEGORY 8: LOADING STATES (10)

### 8.1 Skeleton Shimmer
```css
.skeleton { background: linear-gradient(90deg, var(--color-bg-2) 25%, color-mix(in srgb, var(--color-bg-2) 80%, white) 50%, var(--color-bg-2) 75%); background-size: 200% 100%; animation: shimmer 1.5s infinite; border-radius: var(--radius-sm); }
@keyframes shimmer { from { background-position: 200% 0; } to { background-position: -200% 0; } }
```

### 8.2 Progress Ring (SVG)
```html
<svg class="progress-ring" width="48" height="48"><circle cx="24" cy="24" r="20" fill="none" stroke="var(--color-border)" stroke-width="3"/><circle cx="24" cy="24" r="20" fill="none" stroke="var(--color-accent)" stroke-width="3" stroke-dasharray="126" stroke-dashoffset="126" stroke-linecap="round" style="animation: ring-fill 2s var(--ease-out-expo) forwards"/></svg>
<!-- @keyframes ring-fill { to { stroke-dashoffset: 0; } } -->
```

### 8.3 Dot Loader (3 bouncing)
```css
.dot-loader span { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--color-accent); animation: dot-bounce 1.4s infinite ease-in-out both; }
.dot-loader span:nth-child(1) { animation-delay: -0.32s; } .dot-loader span:nth-child(2) { animation-delay: -0.16s; }
@keyframes dot-bounce { 0%,80%,100% { transform: scale(0); } 40% { transform: scale(1); } }
```

### 8.4 Bar Loader
```css
.bar-loader { width: 100%; height: 3px; background: var(--color-border); overflow: hidden; border-radius: 2px; }
.bar-loader::after { content: ''; display: block; width: 40%; height: 100%; background: var(--color-accent); animation: bar-slide 1.5s infinite; border-radius: 2px; }
@keyframes bar-slide { 0% { transform: translateX(-100%); } 100% { transform: translateX(350%); } }
```

### 8.5 Spinner (simple)
```css
.spinner { width: 24px; height: 24px; border: 2.5px solid var(--color-border); border-top-color: var(--color-accent); border-radius: 50%; animation: spin 0.8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
```

### 8.6-8.10 Quick Loaders
```css
/* 8.6 Pulse */ .pulse-loader { width: 12px; height: 12px; border-radius: 50%; background: var(--color-accent); animation: pulse 1s ease infinite; } @keyframes pulse { 0%,100% { transform: scale(1); opacity: 1; } 50% { transform: scale(1.5); opacity: 0.5; } }
/* 8.7 Typing dots */ .typing span { animation: typing 1.4s infinite; } .typing span:nth-child(2) { animation-delay: 0.2s; } .typing span:nth-child(3) { animation-delay: 0.4s; } @keyframes typing { 0%,60%,100% { opacity: 0.3; transform: translateY(0); } 30% { opacity: 1; transform: translateY(-4px); } }
/* 8.8 Logo morph loader — animate SVG path morphing between shapes */
/* 8.9 Percentage text counter */ // gsap.to({val:0}, {val:100, duration:2, onUpdate() { el.textContent = Math.round(this.targets()[0].val) + '%'; }});
/* 8.10 Stacked bars */ .stacked-loader { display: flex; gap: 3px; align-items: end; } .stacked-loader span { width: 4px; background: var(--color-accent); animation: stack-grow 1s ease infinite; } .stacked-loader span:nth-child(1) { animation-delay: 0s; } .stacked-loader span:nth-child(2) { animation-delay: 0.1s; } .stacked-loader span:nth-child(3) { animation-delay: 0.2s; } @keyframes stack-grow { 0%,100% { height: 12px; } 50% { height: 24px; } }
```

## CATEGORY 9: GESTURE & DRAG (10)

### 9.1 Drag to Dismiss (velocity-based)
```javascript
// Motion (Framer Motion)
<motion.div drag="x" dragConstraints={{ left: 0, right: 0 }} onDragEnd={(e, info) => { if (Math.abs(info.velocity.x) > 500 || Math.abs(info.offset.x) > 150) dismiss(); }} />
```

### 9.2 Swipeable Card Stack
```javascript
// Each card: drag="x", on release check velocity, animate off-screen or snap back
<motion.div drag="x" style={{ rotate, x }} onDragEnd={handleSwipe} whileDrag={{ scale: 1.02 }} />
```

### 9.3 Pull to Refresh
```javascript
// Track touch Y delta, show spinner when pulled > 80px, trigger refresh
let startY = 0; el.addEventListener('touchstart', e => startY = e.touches[0].clientY);
el.addEventListener('touchmove', e => { const dy = e.touches[0].clientY - startY; if (dy > 80) triggerRefresh(); });
```

### 9.4 Bottom Sheet / Drawer (Vaul-style)
```javascript
// Motion: drag="y", dragConstraints, snap points at 0%, 50%, 100%
<motion.div drag="y" dragConstraints={{ top: 0 }} dragElastic={0.1} onDragEnd={(e, info) => { if (info.velocity.y > 500 || info.offset.y > 200) close(); }} />
```

### 9.5 Pinch to Zoom
```javascript
// @use-gesture: usePinch + useGesture for multi-touch
import { useGesture } from '@use-gesture/react';
const bind = useGesture({ onPinch: ({ offset: [s] }) => setScale(s) });
```

### 9.6-9.10 Quick Gesture Patterns
```javascript
// 9.6 Sortable drag list — use dnd-kit or @hello-pangea/dnd
// 9.7 Scroll snap carousel — CSS scroll-snap-type: x mandatory + scroll-snap-align: start
// 9.8 Momentum scroll (custom) — track velocity on touchend, apply deceleration in rAF
// 9.9 Rotate gesture — track angle between two touch points, apply to transform: rotate()
// 9.10 Elastic overscroll — when scrolled past boundary, apply damping: distance * 0.3
```

## CATEGORY 10: THREE.JS / WebGL (20)

### 10.1-10.5 (covered in feature_particles.md and feature_shaders.md)

### 10.6 Flowfield Particles
```javascript
// Noise-driven velocity field: each particle's velocity = noise(x, y, time)
// Use simplex noise to create organic, flowing movement patterns
```

### 10.7 Image Distortion on Hover (Curtains.js style)
```javascript
// Plane with image texture, vertex displacement on hover using noise
// Uniform: uHover (0→1 on mouseenter), displaces vertices in Z
```

### 10.8 Liquid Metal (Raymarching)
```glsl
// Fragment shader: signed distance function for sphere + noise displacement
// Reflect environment, metallic look, mouse-reactive deformation
```

### 10.9 Volumetric Light Rays
```javascript
// Post-processing: render light source to separate target, apply radial blur from light position
```

### 10.10 Interactive 3D Model (drag to rotate)
```javascript
// OrbitControls with damping, or manual: track mouse delta, apply to model rotation with lerp
```

### 10.11-10.20 Quick WebGL Patterns
```javascript
// 10.11 Morphing geometry — lerp between two BufferGeometry position arrays
// 10.12 Audio-reactive — AnalyserNode FFT data drives geometry scale/color
// 10.13 Instanced mesh — 1000+ objects with InstancedMesh for performance
// 10.14 Custom post-processing — EffectComposer + custom ShaderPass
// 10.15 Reflective floor — MeshReflectorMaterial or manual reflection matrix
// 10.16 Particle trails — store last N positions per particle, draw as line
// 10.17 Scroll-driven morph — interpolate geometry based on scroll progress
// 10.18 Wireframe with glow — WireframeGeometry + custom shader with bloom
// 10.19 Floating text (3D) — TextGeometry or troika-three-text
// 10.20 Environment map rotation — slowly rotate HDR env map for living reflections
```

## CATEGORY 11: MICRO-INTERACTIONS (20)

### 11.1 Checkbox Animation
```css
.checkbox-mark { stroke-dasharray: 20; stroke-dashoffset: 20; transition: stroke-dashoffset 0.3s var(--ease-out-expo); }
.checkbox.checked .checkbox-mark { stroke-dashoffset: 0; }
```

### 11.2 Accordion Expand
```css
.accordion-content { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 0.4s var(--ease-out-expo); }
.accordion.open .accordion-content { grid-template-rows: 1fr; }
.accordion-inner { overflow: hidden; }
```

### 11.3 Tab Indicator Slide
```css
.tab-indicator { position: absolute; bottom: 0; height: 2px; background: var(--color-accent); transition: left 0.3s var(--ease-out-expo), width 0.3s var(--ease-out-expo); }
```

### 11.4 Notification Badge Bounce
```css
.badge { animation: badge-pop 0.4s var(--ease-spring); }
@keyframes badge-pop { 0% { transform: scale(0); } 60% { transform: scale(1.2); } 100% { transform: scale(1); } }
```

### 11.5 Toast Enter/Exit
```css
.toast { transform: translateY(0); opacity: 1; transition: all 0.4s var(--ease-out-expo); }
.toast.entering { transform: translateY(100%); opacity: 0; }
.toast.exiting { transform: translateX(100%); opacity: 0; transition-duration: 0.2s; }
```

### 11.6 Like Heart Animation
```css
@keyframes heart-pop { 0% { transform: scale(1); } 25% { transform: scale(1.3); } 50% { transform: scale(0.95); } 100% { transform: scale(1); } }
.heart.liked { color: #ff4757; animation: heart-pop 0.4s var(--ease-spring); }
```

### 11.7 Copy Button Feedback
```css
.copy-btn .icon-check { opacity: 0; transform: scale(0.5); transition: all 0.2s var(--ease-spring); }
.copy-btn.copied .icon-copy { opacity: 0; } .copy-btn.copied .icon-check { opacity: 1; transform: scale(1); }
```

### 11.8 Input Focus Label Float
```css
.float-label { position: absolute; top: 50%; transform: translateY(-50%); transition: all 0.2s var(--ease-out-expo); color: var(--color-text-muted); pointer-events: none; }
.input:focus ~ .float-label, .input:not(:placeholder-shown) ~ .float-label { top: 0; transform: translateY(-100%); font-size: 0.75rem; color: var(--color-accent); }
```

### 11.9 Password Strength Bar
```css
.strength-bar { height: 3px; border-radius: 2px; transition: width 0.4s var(--ease-out-expo), background 0.3s; }
.strength-weak { width: 33%; background: #ff4757; } .strength-medium { width: 66%; background: #ffa502; } .strength-strong { width: 100%; background: #2ed573; }
```

### 11.10 Tooltip Appear
```css
.tooltip { opacity: 0; transform: translateY(4px) scale(0.97); transition: all 0.15s var(--ease-out-expo); pointer-events: none; transform-origin: bottom center; }
.trigger:hover .tooltip { opacity: 1; transform: translateY(0) scale(1); pointer-events: auto; }
```

### 11.11-11.20 Quick Micro-interactions
```css
/* 11.11 Menu hamburger → X morph */ .ham-line { transition: transform 0.3s, opacity 0.2s; } .open .ham-line:nth-child(1) { transform: rotate(45deg) translate(5px, 5px); } .open .ham-line:nth-child(2) { opacity: 0; } .open .ham-line:nth-child(3) { transform: rotate(-45deg) translate(5px, -5px); }
/* 11.12 Avatar stack overlap on hover */ .avatar-stack:hover .avatar { margin-left: -4px; transition: margin 0.3s var(--ease-spring); }
/* 11.13 Chip/tag remove animation */ .chip.removing { transform: scale(0.8); opacity: 0; transition: all 0.2s; }
/* 11.14 Dropdown arrow rotate */ .dropdown-arrow { transition: transform 0.2s; } .open .dropdown-arrow { transform: rotate(180deg); }
/* 11.15 Progress step completion */ .step.complete .circle { background: var(--color-accent); transform: scale(1.1); transition: all 0.3s var(--ease-spring); }
/* 11.16 Sidebar collapse */ .sidebar { width: 260px; transition: width 0.3s var(--ease-out-expo); } .sidebar.collapsed { width: 64px; }
/* 11.17 Card flip (front/back) */ .flip-card { perspective: 1000px; } .flip-inner { transition: transform 0.6s; transform-style: preserve-3d; } .flip-card:hover .flip-inner { transform: rotateY(180deg); } .flip-back { transform: rotateY(180deg); backface-visibility: hidden; }
/* 11.18 Scroll-to-top button appear */ .scroll-top { opacity: 0; transform: translateY(20px); transition: all 0.3s; } .scroll-top.visible { opacity: 1; transform: translateY(0); }
/* 11.19 Image lazy load fade */ img[data-loaded] { opacity: 1; transition: opacity 0.5s; } img:not([data-loaded]) { opacity: 0; }
/* 11.20 Modal backdrop blur */ .backdrop { backdrop-filter: blur(0); transition: backdrop-filter 0.3s; } .backdrop.active { backdrop-filter: blur(8px); }
```

---

## TOTAL COUNT: 200+ animation techniques across 11 categories

| Category | Count |
|---|---|
| Entry / Reveal | 25 |
| Text Effects | 20 |
| Hover Effects | 25 |
| Scroll-Driven | 20 |
| Button & Click | 15 |
| Background Effects | 15 |
| Page Transitions | 10 |
| Loading States | 10 |
| Gesture & Drag | 10 |
| Three.js / WebGL | 20 |
| Micro-interactions | 20 |
| **TOTAL** | **190+** |

Plus the 4 dedicated feature files (cursor, particles, shaders, motion) add ~20 more detailed specs = **210+ total**.

## HOW TO USE THIS LIBRARY

Based on the Three Dials:
- MOTION 1-3: Pick from Categories 1 (CSS-only reveals), 8 (loaders), 11 (micro-interactions only)
- MOTION 4-6: Add Categories 2 (text), 3 (hover), 4 (scroll with GSAP), 5 (buttons)
- MOTION 7-8: Add Categories 6 (backgrounds), 7 (page transitions), 9 (gestures)
- MOTION 9-10: Add Category 10 (Three.js/WebGL), full Category 6, complex Category 4

Never use ALL animations. Pick 5-8 that serve the design. More is not better.
