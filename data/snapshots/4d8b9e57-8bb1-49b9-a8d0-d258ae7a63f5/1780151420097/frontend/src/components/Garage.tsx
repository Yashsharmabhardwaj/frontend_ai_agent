import { useEffect, useRef, useState, Suspense, lazy } from 'react'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { ChevronLeft, ChevronRight, Palette, RotateCw, Maximize2 } from 'lucide-react'
import { GlassCard } from './ui/GlassCard'
import { Button } from './ui/Button'

// Lazy load 3D scene
const GarageScene = lazy(() => import('./GarageScene'))

gsap.registerPlugin(ScrollTrigger)

const cars = [
  {
    id: '1',
    name: 'APX-24',
    team: 'Apex Racing',
    year: 2024,
    description: 'The evolution of speed. Carbon fiber monocoque with active aerodynamics.',
    specs: { weight: '798 kg', power: '1050 hp', drag: '0.23 Cd' },
    colors: { primary: '#dc3220', secondary: '#1a1a1f', accent: '#00ffff' }
  },
  {
    id: '2',
    name: 'APX-23',
    team: 'Apex Racing',
    year: 2023,
    description: 'Championship contender. Ground-effect mastery with refined suspension.',
    specs: { weight: '796 kg', power: '1030 hp', drag: '0.25 Cd' },
    colors: { primary: '#1e3a5f', secondary: '#c9a227', accent: '#ffffff' }
  },
  {
    id: '3',
    name: 'APX-X',
    team: 'Apex Racing',
    year: 2025,
    description: 'Prototype future. Concept aerodynamics with sustainable fuels.',
    specs: { weight: '795 kg', power: '1100 hp', drag: '0.20 Cd' },
    colors: { primary: '#00ff88', secondary: '#0d0d11', accent: '#ff00ff' }
  }
]

export function Garage() {
  const sectionRef = useRef<HTMLElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const [activeCar, setActiveCar] = useState(0)
  const [customColor, setCustomColor] = useState(cars[0].colors.primary)
  const triggersRef = useRef<ScrollTrigger[]>([])

  useEffect(() => {
    const section = sectionRef.current
    const container = containerRef.current
    if (!section || !container) return

    // Horizontal scroll pinning
    const st = ScrollTrigger.create({
      trigger: section,
      start: 'top top',
      end: () => `+=${window.innerWidth}`,
      pin: true,
      scrub: 1,
      anticipatePin: 1,
      onUpdate: (self) => {
        const progress = self.progress
        const newIndex = Math.min(Math.floor(progress * cars.length), cars.length - 1)
        if (newIndex !== activeCar) {
          setActiveCar(newIndex)
          setCustomColor(cars[newIndex].colors.primary)
        }
        
        // Move container horizontally
        gsap.set(container, {
          x: -progress * (container.scrollWidth - window.innerWidth)
        })
      }
    })
    triggersRef.current.push(st)

    return () => {
      triggersRef.current.forEach(t => t.kill())
      triggersRef.current = []
    }
  }, [activeCar])

  const currentCar = cars[activeCar]

  return (
    <section 
      ref={sectionRef}
      id="garage"
      className="relative h-screen bg-apex-bg overflow-hidden"
    >
      {/* Background */}
      <div className="absolute inset-0 carbon-pattern opacity-50" />
      
      {/* 3D Scene */}
      <div className="absolute inset-0 z-0">
        <Suspense fallback={null}>
          <GarageScene 
            carIndex={activeCar}
            primaryColor={customColor}
          />
        </Suspense>
      </div>

      {/* UI Overlay */}
      <div className="relative z-10 h-full flex flex-col justify-between p-6 md:p-12">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <span className="font-mono text-xs tracking-widest text-apex-accent uppercase">
              Interactive Garage
            </span>
            <h2 className="text-display font-display font-bold text-apex-text">
              {currentCar.name}
            </h2>
          </div>
          
          {/* Car selector */}
          <div className="flex items-center gap-4">
            <button 
              onClick={() => setActiveCar(Math.max(0, activeCar - 1))}
              className="p-3 glass rounded-full hover:border-apex-accent transition-colors"
              disabled={activeCar === 0}
            >
              <ChevronLeft className="w-5 h-5" />
            </button>
            <span className="font-mono text-sm">
              {String(activeCar + 1).padStart(2, '0')} / {String(cars.length).padStart(2, '0')}
            </span>
            <button 
              onClick={() => setActiveCar(Math.min(cars.length - 1, activeCar + 1))}
              className="p-3 glass rounded-full hover:border-apex-accent transition-colors"
              disabled={activeCar === cars.length - 1}
            >
              <ChevronRight className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Info Panel */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl">
          {/* Description */}
          <GlassCard className="md:col-span-2" intensity="high">
            <p className="font-body text-apex-text leading-relaxed mb-6">
              {currentCar.description}
            </p>
            <div className="flex flex-wrap gap-4">
              <Button variant="secondary" size="sm">
                <RotateCw className="w-4 h-4 mr-2" />
                Rotate View
              </Button>
              <Button variant="secondary" size="sm">
                <Maximize2 className="w-4 h-4 mr-2" />
                Full Screen
              </Button>
            </div>
          </GlassCard>

          {/* Customization */}
          <GlassCard intensity="high">
            <div className="flex items-center gap-2 mb-4">
              <Palette className="w-4 h-4 text-apex-accent" />
              <span className="font-mono text-xs uppercase tracking-wider">Livery</span>
            </div>
            
            <div className="flex gap-3 mb-6">
              {Object.values(cars[activeCar].colors).map((color, i) => (
                <button
                  key={i}
                  onClick={() => setCustomColor(color)}
                  className={`w-10 h-10 rounded-lg border-2 transition-all ${
                    customColor === color ? 'border-apex-text scale-110' : 'border-transparent'
                  }`}
                  style={{ backgroundColor: color }}
                />
              ))}
            </div>

            <div className="space-y-3 font-mono text-xs">
              {Object.entries(currentCar.specs).map(([key, value]) => (
                <div key={key} className="flex justify-between">
                  <span className="text-apex-muted uppercase">{key}</span>
                  <span className="text-apex-text">{value}</span>
                </div>
              ))}
            </div>
          </GlassCard>
        </div>
      </div>

      {/* Horizontal scroll container (invisible, for GSAP) */}
      <div 
        ref={containerRef}
        className="absolute top-0 left-0 h-full flex opacity-0 pointer-events-none"
        style={{ width: `${cars.length * 100}vw` }}
      >
        {cars.map((car) => (
          <div key={car.id} className="w-screen h-full flex-shrink-0" />
        ))}
      </div>
    </section>
  )
}
