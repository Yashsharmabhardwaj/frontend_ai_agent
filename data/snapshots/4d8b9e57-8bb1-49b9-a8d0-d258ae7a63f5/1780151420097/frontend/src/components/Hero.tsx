import { useEffect, useRef, Suspense, lazy } from 'react'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useMousePosition } from '@/hooks/useMousePosition'
import { Button } from './ui/Button'

// Lazy load heavy 3D components
const HeroScene = lazy(() => import('./HeroScene'))

gsap.registerPlugin(ScrollTrigger)

export function Hero() {
  const sectionRef = useRef<HTMLElement>(null)
  const headlineRef = useRef<HTMLHeadingElement>(null)
  const subheadRef = useRef<HTMLParagraphElement>(null)
  const ctaRef = useRef<HTMLDivElement>(null)
  const { normalizedX, normalizedY } = useMousePosition()
  const triggersRef = useRef<ScrollTrigger[]>([])

  useEffect(() => {
    const section = sectionRef.current
    if (!section) return

    // Initial reveal animation
    const tl = gsap.timeline({ delay: 0.5 })
    
    tl.fromTo(headlineRef.current, 
      { y: 100, opacity: 0 },
      { y: 0, opacity: 1, duration: 1.2, ease: 'expo.out' }
    )
    .fromTo(subheadRef.current,
      { y: 50, opacity: 0 },
      { y: 0, opacity: 1, duration: 0.8, ease: 'expo.out' },
      '-=0.6'
    )
    .fromTo(ctaRef.current,
      { y: 30, opacity: 0 },
      { y: 0, opacity: 1, duration: 0.6, ease: 'expo.out' },
      '-=0.4'
    )

    // Parallax on scroll
    const st = ScrollTrigger.create({
      trigger: section,
      start: 'top top',
      end: 'bottom top',
      scrub: 1,
      onUpdate: (self) => {
        const progress = self.progress
        gsap.set(headlineRef.current, { y: progress * 100 })
        gsap.set(subheadRef.current, { y: progress * 50 })
      }
    })
    triggersRef.current.push(st)

    return () => {
      tl.kill()
      triggersRef.current.forEach(t => t.kill())
      triggersRef.current = []
    }
  }, [])

  // Mouse parallax for text
  useEffect(() => {
    if (!headlineRef.current) return
    
    gsap.to(headlineRef.current, {
      x: normalizedX * 20,
      y: normalizedY * 10,
      duration: 0.5,
      ease: 'power2.out'
    })
  }, [normalizedX, normalizedY])

  return (
    <section 
      ref={sectionRef}
      id="hero"
      className="relative min-h-screen flex items-center justify-center overflow-hidden"
    >
      {/* 3D Background */}
      <div className="absolute inset-0 z-0">
        <Suspense fallback={
          <div className="w-full h-full bg-apex-bg flex items-center justify-center">
            <div className="font-mono text-apex-muted">Loading Experience...</div>
          </div>
        }>
          <HeroScene />
        </Suspense>
      </div>

      {/* Content */}
      <div className="relative z-10 max-w-7xl mx-auto px-6 text-center">
        {/* Eyebrow */}
        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full glass mb-8">
          <span className="w-2 h-2 rounded-full bg-apex-accent animate-pulse" />
          <span className="font-mono text-xs tracking-widest text-apex-muted uppercase">
            2024 Season Live
          </span>
        </div>

        {/* Headline */}
        <h1 
          ref={headlineRef}
          className="text-hero font-display font-bold text-apex-text mb-6"
        >
          PRECISION<br />
          <span className="text-apex-accent">PERFORMANCE</span><br />
          PERFECTION
        </h1>

        {/* Subhead */}
        <p 
          ref={subheadRef}
          className="max-w-2xl mx-auto font-body text-lg md:text-xl text-apex-muted mb-10 leading-relaxed"
        >
          Experience the pinnacle of motorsport engineering. Where milliseconds 
          define legends and every corner writes history.
        </p>

        {/* CTA */}
        <div ref={ctaRef} className="flex flex-col sm:flex-row items-center justify-center gap-4">
          <Button size="lg" data-cursor="active">
            Explore Garage
          </Button>
          <Button variant="secondary" size="lg" data-cursor="active">
            Watch Live Race
          </Button>
        </div>
      </div>

      {/* Speed lines */}
      <div className="absolute inset-0 pointer-events-none overflow-hidden z-5">
        {[...Array(5)].map((_, i) => (
          <div
            key={i}
            className="speed-line"
            style={{
              top: `${20 + i * 15}%`,
              width: `${100 + Math.random() * 200}px`,
              left: `${-100 - Math.random() * 100}px`,
              animationDelay: `${i * 0.3}s`,
              animationDuration: `${2 + Math.random()}s`,
            }}
          />
        ))}
      </div>

      {/* Bottom gradient */}
      <div className="absolute bottom-0 left-0 right-0 h-32 bg-gradient-to-t from-apex-bg to-transparent z-10" />
    </section>
  )
}
