## 3D Assets — MANDATORY (never ship broken placeholders)

LLMs cannot emit real binary `.glb`, `.jpg`, or `.mp3` files. Follow these rules exactly.

### FORBIDDEN (will crash the site)

- Text files pretending to be assets: `[Placeholder...]`, `<This is a binary GLB...>`, `// FILE: public/models/foo.glb` with non-binary content
- `useGLTF('/models/...')` when no valid GLB exists
- Hard-coded `nodes.watch` / `materials.case` without inspecting the loaded scene

### REQUIRED strategy (pick ONE primary path)

**A) Public CDN GLB (preferred for products)**

Use a real URL from Khronos sample models or similar:

```tsx
useGLTF('https://vazxmixjsiawhamofees.supabase.co/storage/v1/object/public/models/watch/model.gltf')
// or Drei helper:
<Model url="https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Models/master/2.0/DamagedHelmet/glTF-Binary/DamagedHelmet.glb" />
```

**B) Procedural hero mesh (no external binary)**

Build the hero in code so the site always runs:

```tsx
import { MeshDistortMaterial, Float } from '@react-three/drei'

function HeroMesh() {
  return (
    <Float speed={1.5} rotationIntensity={0.4}>
      <mesh castShadow receiveShadow>
        <torusKnotGeometry args={[1, 0.35, 256, 32]} />
        <MeshDistortMaterial color="#c9a227" metalness={0.95} roughness={0.15} distort={0.15} speed={2} />
      </mesh>
    </Float>
  )
}
```

**C) `@react-three/drei` primitives** — `RoundedBox`, `Sphere`, `Torus`, combined for product silhouettes

### React Three Fiber stack (when framework is React/Next)

- `three` + `@react-three/fiber` + `@react-three/drei`
- Use `Canvas` with `dpr={[1, 2]}`, `gl={{ antialias: true, alpha: true }}`
- `colorSpace={THREE.SRGBColorSpace}` and `gl.toneMapping = THREE.ACESFilmicToneMapping` (Three r152+)
- Do NOT use deprecated `sRGBEncoding` / `outputEncoding`
- Lenis: `@studio-freight/react-lenis` OR `lenis` — match package.json exactly
- Wrap 3D sections in `dynamic(() => import(...), { ssr: false })` for Next.js

### Scene robustness

```tsx
const { scene } = useGLTF(url)
useEffect(() => {
  scene.traverse((child) => {
    if ((child as THREE.Mesh).isMesh) {
      child.castShadow = child.receiveShadow = true
    }
  })
}, [scene])
```

If using GLB nodes by name, guard with optional chaining or traverse materials — never assume names exist.

### Textures

Use `useTexture` with CDN URLs, or procedural materials (`MeshStandardMaterial` + `envMap` from `<Environment preset="city" />`).
Do not create fake `.jpg` files in `public/textures/`.

### Audio

Skip ambient MP3 unless you have a real URL; use Web Audio API tone or omit.

### Performance

- `Suspense` + `<Loader />` from drei around async models
- Reduce `dpr` on mobile; cap particle counts
- `dispose` geometries/materials on unmount
