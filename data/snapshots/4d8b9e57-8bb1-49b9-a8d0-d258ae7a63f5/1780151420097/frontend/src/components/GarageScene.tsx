import { useRef, useMemo } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { Environment, Grid, MeshReflectorMaterial } from '@react-three/drei'
import * as THREE from 'three'
import { useMousePosition } from '@/hooks/useMousePosition'

interface GarageSceneProps {
  carIndex: number;
  primaryColor: string;
}

// Simplified car representation
function CarModel({ primaryColor }: { primaryColor: string }) {
  const groupRef = useRef<THREE.Group>(null)
  const { normalizedX, normalizedY } = useMousePosition()
  
  useFrame((state) => {
    if (!groupRef.current) return
    
    // Smooth look-at mouse
    const targetRotationX = normalizedY * 0.3
    const targetRotationY = normalizedX * 0.5 + Math.sin(state.clock.elapsedTime * 0.2) * 0.1
    
    groupRef.current.rotation.x = THREE.MathUtils.lerp(groupRef.current.rotation.x, targetRotationX, 0.05)
    groupRef.current.rotation.y = THREE.MathUtils.lerp(groupRef.current.rotation.y, targetRotationY, 0.05)
  })

  const color = useMemo(() => new THREE.Color(primaryColor), [primaryColor])

  return (
    <group ref={groupRef} position={[0, 0.5, 0]}>
      {/* Main chassis */}
      <mesh scale={[3.5, 0.6, 1.4]}>
        <boxGeometry args={[1, 1, 1]} />
        <meshStandardMaterial 
          color={color}
          metalness={0.9}
          roughness={0.1}
        />
      </mesh>
      
      {/* Nose cone */}
      <mesh position={[-2, -0.1, 0]} scale={[1, 0.3, 0.8]}>
        <coneGeometry args={[0.5, 1, 32]} rotation={[0, 0, -Math.PI / 2]} />
        <meshStandardMaterial color={color} metalness={0.9} roughness={0.1} />
      </mesh>
      
      {/* Cockpit */}
      <mesh position={[0, 0.4, 0]} scale={[1, 0.5, 0.6]}>
        <boxGeometry />
        <meshStandardMaterial color="#0d0d11" metalness={0.8} roughness={0.3} />
      </mesh>
      
      {/* Rear wing */}
      <mesh position={[2, 0.5, 0]} scale={[0.2, 0.8, 1.8]}>
        <boxGeometry />
        <meshStandardMaterial color="#1a1a1f" metalness={0.9} roughness={0.1} />
      </mesh>
      
      {/* Wheels */}
      {[[-1.2, -0.3, 0.9], [-1.2, -0.3, -0.9], [1.2, -0.3, 0.9], [1.2, -0.3, -0.9]].map((pos, i) => (
        <mesh key={i} position={pos as [number, number, number]}>
          <cylinderGeometry args={[0.35, 0.35, 0.25, 32]} rotation={[0, 0, Math.PI / 2]} />
          <meshStandardMaterial color="#1a1a1f" metalness={0.95} roughness={0.05} />
        </mesh>
      ))}
    </group>
  )
}

// Floor with reflections
function ReflectiveFloor() {
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.5, 0]}>
      <planeGeometry args={[50, 50]} />
      <MeshReflectorMaterial
        blur={[300, 100]}
        resolution={1024}
        mixBlur={1}
        mixStrength={40}
        roughness={1}
        depthScale={1.2}
        minDepthThreshold={0.4}
        maxDepthThreshold={1.4}
        color="#0d0d11"
        metalness={0.8}
      />
    </mesh>
  )
}

// Lighting
function GarageLighting() {
  return (
    <>
      <ambientLight intensity={0.3} />
      <spotLight position={[10, 10, 10]} intensity={2} angle={0.5} penumbra={0.5} />
      <spotLight position={[-10, 10, -10]} intensity={1.5} angle={0.5} penumbra={0.5} color="#dc3220" />
      <pointLight position={[0, 5, 0]} intensity={1} color="#ffffff" />
    </>
  )
}

export default function GarageScene({ carIndex, primaryColor }: GarageSceneProps) {
  return (
    <Canvas
      camera={{ position: [5, 3, 6], fov: 45 }}
      dpr={[1, 2]}
      gl={{ antialias: true, alpha: true }}
    >
      <color attach="background" args={['#0d0d11']} />
      <fog attach="fog" args={['#0d0d11', 10, 30]} />
      
      <GarageLighting />
      <CarModel primaryColor={primaryColor} />
      <ReflectiveFloor />
      <Grid 
        position={[0, -0.49, 0]} 
        args={[30, 30]} 
        cellSize={1} 
        cellThickness={0.5} 
        cellColor="#333"
        sectionSize={5}
        sectionThickness={1}
        sectionColor="#444"
        fadeDistance={25}
        fadeStrength={1}
        infiniteGrid
      />
      <Environment preset="studio" />
    </Canvas>
  )
}
