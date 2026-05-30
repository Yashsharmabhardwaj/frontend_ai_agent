## PARTICLES FEATURE — implement exactly to this spec

Minimum requirements:
- BufferGeometry with positions, sizes, velocities arrays
- 2500 particles on desktop, 800 on mobile
- 3 size classes: 0.02, 0.05, 0.10
- Mouse repulsion within radius 2.0
- Velocity-based movement (not just rotation)
- Colors from theme palette (use vertex colors or uniform array)

Do NOT: make all particles the same size, same color, same speed.
Do NOT: use THREE.Points with PointsMaterial and a single color.
Do NOT: just rotate the particle mesh — particles must move individually.

```javascript
const count = window.innerWidth < 768 ? 800 : 2500;
const positions = new Float32Array(count * 3);
const sizes = new Float32Array(count);
const velocities = new Float32Array(count * 3);

for (let i = 0; i < count; i++) {
  positions[i*3]   = (Math.random()-0.5) * 20;
  positions[i*3+1] = (Math.random()-0.5) * 20;
  positions[i*3+2] = (Math.random()-0.5) * 10;
  sizes[i] = Math.random() < 0.7 ? 0.02 : Math.random() < 0.9 ? 0.05 : 0.1;
  velocities[i*3]   = (Math.random()-0.5) * 0.003;
  velocities[i*3+1] = (Math.random()-0.5) * 0.003;
}
```
