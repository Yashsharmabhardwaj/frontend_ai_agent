import { useRef, useMemo, useEffect } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { Environment, Float, MeshDistortMaterial, Sphere } from '@react-three/drei'
import * as THREE from 'three'
import { useMousePosition } from '@/hooks/useMousePosition'

// Particle field component
function ParticleField() {
  const pointsRef = useRef<THREE.Points>(null)
  const { normalizedX, normalizedY } = useMousePosition()
  
  const particles = useMemo(() => {
    const count = 800
    const positions = new Float32Array(count * 3)
    const velocities = new Float32Array(count)
    
    for (let i = 0; i < count; i++) {
      positions[i * 3] = (Math.random() - 0.5) * 20
      positions[i * 3 + 1] = (Math.random() - 0.5) * 20
      positions[i * 3 + 2] = (Math.random() - 0.5) * 10
      velocities[i] = Math.random() * 0.02 + 0.01
    }
    
    return { positions, velocities }
  }, [])

  useFrame((state) => {
    if (!pointsRef.current) return
    
    const positions = pointsRef.current.geometry.attributes.position.array as Float32Array
    
    for (let i = 0; i < 800; i++) {
      // Float upward
      positions[i * 3 + 1] += particles.velocities[i]
      
      // Reset if too high
      if (positions[i * 3 + 1] > 10) {
        positions[i * 3 + 1] = -10
      }
      
      // Mouse interaction
      positions[i * 3] += normalizedX * 0.01
    }
    
    pointsRef.current.geometry.attributes.position.needsUpdate = true
    pointsRef.current.rotation.y = state.clock.elapsedTime * 0.05
  })

  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={particles.positions.length / 3}
          array={particles.positions}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial
        size={0.05}
        color="#dc3220"
        transparent
        opacity={0.6}
        sizeAttenuation
      />
    </points>
  )
}

// Abstract car shape using distorted spheres
function AbstractCar() {
  const groupRef = useRef<THREE.Group>(null)
  const { normalizedX, normalizedY } = useMousePosition()
  
  useFrame((state) => {
    if (!groupRef.current) return
    
    // Gentle rotation
    groupRef.current.rotation.y = Math.sin(state.clock.elapsedTime * 0.3) * 0.3
    
    // Mouse parallax
    groupRef.current.rotation.x = THREE.MathUtils.lerp(
      groupRef.current.rotation.x,
      normalizedY * 0.2,
      0.05
    )
    groupRef.current.rotation.z = THREE.MathUtils.lerp(
      groupRef.current.rotation.z,
      -normalizedX * 0.1,
      0.05
    )
  })

  return (
    <group ref={groupRef} position={[0, 0, -2]}>
      {/* Main body - elongated sphere */}
      <Float speed={2} rotationIntensity={0.1} floatIntensity={0.5}>
        <mesh scale={[4, 1, 1.5]}>
          <sphereGeometry args={[1, 64, 64]} />
          <MeshDistortMaterial
            color="#1a1a1f"
            metalness={0.9}
            roughness={0.1}
            distort={0.1}
            speed={2}
            envMapIntensity={1.5}
          />
        </mesh>
      </Float>
      
      {/* Cockpit */}
      <mesh position={[0.5, 0.3, 0]} scale={[1, 0.4, 0.6]}>
        <sphereGeometry args={[0.8, 32, 32]} />
        <meshStandardMaterial
          color="#0d0d11"
          metalness={0.8}
          roughness={0.2}
        />
      </mesh>
      
      {/* Front wing - flattened spheres */}
      <mesh position={[-3, -0.3, 0]} scale={[1, 0.2, 2.5]}>
        <sphereGeometry args={[0.8, 32, 32]} />
        <meshStandardMaterial
          color="#dc3220"
          metalness={0.9}
          roughness={0.1}
          emissive="#dc3220"
          emissiveIntensity={0.2}
        />
      </mesh>
      
      {/* Rear wing */}
      <mesh position={[3, 0.5, 0]} scale={[0.3, 1.2, 2]}>
        <boxGeometry />
        <meshStandardMaterial
          color="#1a1a1f"
          metalness={0.9}
          roughness={0.1}
        />
      </mesh>
      
      {/* Wheels */}
      {[[-2, -0.8, 1.2], [-2, -0.8, -1.2], [2, -0.8, 1.2], [2, -0.8, -1.2]].map((pos, i) => (
        <mesh key={i} position={pos as [number, number, number]} scale={[0.6, 0.6, 0.3]}>
          <cylinderGeometry args={[0.5, 0.5, 1, 32]} rotation={[0, 0, Math.PI / 2]} />
          <meshStandardMaterial
            color="#1a1a1f"
            metalness={0.95}
            roughness={0.05}
          />
        </mesh>
      ))}
    </group>
  )
}

// Lighting setup
function Lighting() {
  return (
    <>
      <ambientLight intensity={0.2} />
      <directionalLight position={[5, 8, 5]} intensity={2} color="#ffffff" />
      <pointLight position={[-5, 2, 3]} intensity={1.5} color="#dc3220" />
      <pointLight position={[5, -2, -3]} intensity={1} color="#00ffff" />
      <spotLight
        position={[0, 10, 0]}
        angle={0.5}
        penumbra={0.5}
        intensity={1}
        color="#ffffff"
      />
    </>
  )
}

// Camera controller
function CameraController() {
  const { camera } = useThree()
  const { normalizedX, normalizedY } = useMousePosition()
  
  useFrame(() => {
    camera.position.x = THREE.MathUtils.lerp(camera.position.x, normalizedX * 0.5, 0.02)
    camera.position.y = THREE.MathUtils.lerp(camera.position.y, normalizedY * 0.3 + 2, 0.02)
    camera.lookAt(0, 0, 0)
  })
  
  return null
}

export default function HeroScene() {
  return (
    <Canvas
      camera={{ position: [0, 2, 8], fov: 45 }}
      dpr={[1, 2]}
      gl={{ 
        antialias: true, 
        alpha: true,
        toneMapping: THREE.ACESFilmicToneMapping,
        toneMappingExposure: 1.2
      }}
    >
      <color attach="background" args={['#0d0d11']} />
      <fog attach="fog" args={['#0d0d11', 8, 20]} />
      
      <CameraController />
      <Lighting />
      
      <ParticleField />
      <AbstractCar />
      
      <Environment preset="city" />
    </Canvas>
  )
}
