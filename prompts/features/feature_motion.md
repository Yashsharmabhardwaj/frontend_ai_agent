## MOTION (Framer Motion) FEATURE — implement exactly to this spec

### Install:
```bash
npm install motion
```

### Import (use `motion/react`, NOT `framer-motion`):
```jsx
import { motion, useMotionValue, useTransform, useSpring, useScroll, AnimatePresence } from 'motion/react';
```

### CRITICAL: Hardware Acceleration Rule

```jsx
// ❌ NOT hardware accelerated (main thread, drops frames under load)
<motion.div animate={{ x: 100, y: 50 }} />

// ✅ Hardware accelerated (GPU, stays smooth)
<motion.div animate={{ transform: 'translate(100px, 50px)' }} />
```

### CRITICAL: Never useState for continuous values

```jsx
// ❌ WRONG — re-renders on every mouse move, collapses on mobile
const [mouseX, setMouseX] = useState(0);

// ✅ CORRECT — no re-renders, smooth 60fps
const mouseX = useMotionValue(0);
const mouseY = useMotionValue(0);

useEffect(() => {
  const handleMove = (e) => {
    mouseX.set(e.clientX);
    mouseY.set(e.clientY);
  };
  window.addEventListener('mousemove', handleMove);
  return () => window.removeEventListener('mousemove', handleMove);
}, []);
```

### Spring Configuration:

```jsx
// Apple-style (easier to reason about)
const spring = useSpring(mouseX, { duration: 0.5, bounce: 0.2 });

// Physics-based (more control)
const spring = useSpring(mouseX, { stiffness: 100, damping: 20, mass: 1 });

// Keep bounce subtle (0.1-0.3). No bounce for most UI. Use for drag/gesture.
```

### Scroll-linked animations:

```jsx
const { scrollYProgress } = useScroll();
const opacity = useTransform(scrollYProgress, [0, 0.3], [1, 0]);
const scale = useTransform(scrollYProgress, [0, 0.5], [1, 0.8]);
const y = useTransform(scrollYProgress, [0, 1], ['0%', '-30%']);
```

### AnimatePresence for mount/unmount:

```jsx
<AnimatePresence mode="wait">
  {isVisible && (
    <motion.div
      key="modal"
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.95 }}
      transition={{ duration: 0.2, ease: [0.16, 1, 0.3, 1] }}
    />
  )}
</AnimatePresence>
```

### Drag with momentum:

```jsx
<motion.div
  drag
  dragConstraints={{ left: -100, right: 100, top: -100, bottom: 100 }}
  dragElastic={0.1}
  whileDrag={{ scale: 1.05 }}
  onDragEnd={(e, info) => {
    if (Math.abs(info.velocity.x) > 500) dismiss();
  }}
/>
```
