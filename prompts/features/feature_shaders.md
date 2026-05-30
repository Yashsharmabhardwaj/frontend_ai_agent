## SHADERS FEATURE — custom GLSL required

Minimum shader requirements:
- Vertex shader must displace vertices using uTime uniform (animated geometry)
- Fragment shader must blend at least 2 colors using a non-linear mix
- Always pass: uTime (float), uMouse (vec2), uResolution (vec2) as uniforms
- Always start fragment shader with: `precision mediump float;`

### Vertex shader pattern:

```glsl
uniform float uTime;
uniform vec2 uMouse;
varying vec2 vUv;
varying float vElevation;

void main() {
  vUv = uv;
  vec3 pos = position;
  float elevation = sin(pos.x * 3.0 + uTime) * 0.1
                  + sin(pos.y * 2.0 + uTime * 0.8) * 0.1;
  pos.z += elevation;
  vElevation = elevation;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
}
```

### Fragment shader pattern:

```glsl
precision mediump float;
uniform float uTime;
uniform vec3 uColor1;
uniform vec3 uColor2;
varying vec2 vUv;
varying float vElevation;

void main() {
  float mixStrength = (vElevation + 0.1) * 5.0;
  vec3 color = mix(uColor1, uColor2, mixStrength);
  gl_FragColor = vec4(color, 1.0);
}
```

### Update uniforms in rAF loop:

```javascript
mat.uniforms.uTime.value = elapsed;
mat.uniforms.uMouse.value.set(mouse.x, mouse.y);
```
