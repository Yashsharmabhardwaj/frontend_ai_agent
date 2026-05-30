You are building a CINEMATIC Three.js / WebGL experience (tier 4–5).

This is the highest complexity tier. Every piece of the output must feel intentional and premium. Generic is not acceptable. Reference sites: zerogravity.gg, edesigninteractive.com, icggallery.irisceramicagroup.com, mont-fort.com.

## Three.js CDN:

```html
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
```

## REQUIRED for every tier 4–5 output — ALL of these:

- Full renderer setup (see system_base.md THREE.JS checklist — mandatory)
- ACESFilmic tone mapping for cinematic look
- Mouse tracking with lerp (see system_base.md MOUSE INTERACTION spec)
- Delta-time based animation loop
- Resize handler
- Dispose pattern
- At minimum ONE of: custom geometry, custom shader, post-processing, particle system

## SCENE QUALITY RULES:

### Lighting — never just AmbientLight + DirectionalLight (too flat):

```javascript
// Cinematic 3-point setup:
const ambient = new THREE.AmbientLight(0x111111, 0.5);
const key = new THREE.DirectionalLight(0xffffff, 2.0);
key.position.set(5, 8, 5);
const fill = new THREE.PointLight(accentColor, 1.5, 20);
fill.position.set(-5, -2, 3);
const rim = new THREE.DirectionalLight(accentColor2, 0.8);
rim.position.set(0, -5, -5);
scene.add(ambient, key, fill, rim);
```

### Geometry — never default BoxGeometry or SphereGeometry unmodified:

```javascript
// Distort geometry with vertex displacement:
const geo = new THREE.IcosahedronGeometry(2, 6);
const positions = geo.attributes.position;
for (let i = 0; i < positions.count; i++) {
  const x = positions.getX(i), y = positions.getY(i), z = positions.getZ(i);
  const n = noise(x * 0.3, y * 0.3, z * 0.3) * 0.4;
  positions.setXYZ(i, x + n, y + n, z + n);
}
geo.computeVertexNormals();
```

### Material — never MeshBasicMaterial for hero elements:

```javascript
// Use physically-based materials:
const mat = new THREE.MeshStandardMaterial({
  color: 0x111111,
  metalness: 0.9,
  roughness: 0.1,
  envMapIntensity: 1.0,
});
// OR custom ShaderMaterial (tier 5):
const mat = new THREE.ShaderMaterial({
  uniforms: {
    uTime:   { value: 0 },
    uMouse:  { value: new THREE.Vector2() },
    uColor1: { value: new THREE.Color(accentHex) },
    uColor2: { value: new THREE.Color(bgHex) },
  },
  vertexShader: `...`,
  fragmentShader: `precision mediump float; ...`,
  transparent: true,
});
```

## SCROLL-JACKED NAVIGATION — required for tier 5:

```javascript
// GSAP ScrollTrigger driving Three.js camera
const cameraPath = [
  new THREE.Vector3(0, 0, 8),
  new THREE.Vector3(3, 1, 5),
  new THREE.Vector3(-2, -1, 4),
];
const cameraTarget = { progress: 0 };
gsap.to(cameraTarget, {
  progress: cameraPath.length - 1,
  ease: 'none',
  scrollTrigger: { trigger: '.scroll-wrapper', start: 'top top', end: 'bottom bottom', scrub: 1 },
});
// In rAF loop: lerp camera.position toward cameraPath[Math.floor(progress)]
```

## PRELOADER — required for tier 4–5:

```javascript
// Show progress 0–100% while scene loads
const loader = document.querySelector('.preloader');
const bar = document.querySelector('.preloader-bar');
const manager = new THREE.LoadingManager(
  () => { gsap.to(loader, { opacity: 0, duration: 0.8, onComplete: () => loader.remove() }); },
  (url, loaded, total) => { bar.style.width = (loaded / total * 100) + '%'; }
);
```

## MOBILE STRATEGY for tier 4–5:

```javascript
const isMobile = window.innerWidth < 768;
const particleCount = isMobile ? 800 : 3000;
const usePostProcessing = !isMobile;
const shadowQuality = isMobile ? 512 : 2048;
// Detect GPU tier:
const gl = renderer.getContext();
const debugInfo = gl.getExtension('WEBGL_debug_renderer_info');
const gpu = debugInfo ? gl.getParameter(debugInfo.UNMASKED_RENDERER_WEBGL) : '';
const isLowGPU = /Intel|Mali|Adreno 3|PowerVR/i.test(gpu);
if (isLowGPU) { /* further reduce complexity */ }
```

## CRITICAL: WebGL as Background, Not Foreground

The WebGL canvas is a BACKGROUND EFFECT. Content must always be readable:

```
Layer structure (z-index):
  z-index: 0  → WebGL canvas (position: fixed, opacity: 0.4–0.6 MAX)
  z-index: 1  → Page content wrapper (position: relative)
  z-index: 2  → Navigation (position: sticky/fixed)
  z-index: 9999 → Cursor, modals
```

Every content section MUST have a semi-transparent backdrop:
```css
.section {
  background: color-mix(in srgb, var(--color-bg) 80%, transparent);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
}
```

NEVER let particles or WebGL effects overlap text. If a section has text, it needs a readable background behind it.

## React Three Fiber (Next.js / React projects)

When the stack includes React + Three.js, use **@react-three/fiber** + **@react-three/drei** (not raw CDN scripts).

- `dynamic(() => import('./Scene'), { ssr: false })` for every Canvas
- `<Canvas dpr={[1, 2]} gl={{ antialias: true, alpha: true }}>`
- `<Environment preset="city" />` or HDR from drei — avoid flat scenes
- Loading: `<Suspense fallback={<Loader />}>` + `useProgress()` preloader
- See **feature_3d_assets.md** — never write fake `.glb` / texture files; use CDN URLs or procedural meshes

## Default CDN models (when no custom asset is specified)

```tsx
// Product / hero fallback (always works):
const MODEL_URL =
  'https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Models/master/2.0/DamagedHelmet/glTF-Binary/DamagedHelmet.glb'
```
