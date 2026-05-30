import { useEffect, useRef } from 'react'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { GlassCard } from './ui/GlassCard'
import { AnimatedCounter } from './ui/AnimatedCounter'
import { Activity, Gauge, Wind, Weight, Zap, Timer } from 'lucide-react'

gsap.registerPlugin(ScrollTrigger)

const stats = [
  { 
    icon: Zap, 
    label: 'Top Speed', 
    value: 372, 
    suffix: ' km/h',
    subtext: 'Monza straight, 2023'
  },
  { 
    icon: Activity, 
    label: 'Horsepower', 
    value: 1050, 
    suffix: ' hp',
    subtext: 'Hybrid power unit'
  },
  { 
    icon: Wind, 
    label: 'Aerodynamics', 
    value: 9.8, 
    suffix: '/10',
    subtext: 'CFD verified score'
  },
  { 
    icon: Weight, 
    label: 'Downforce', 
    value: 3500, 
    suffix: ' kg',
    subtext: 'At 300 km/h'
  },
  { 
    icon: Gauge, 
    label: '0-100 km/h', 
    value: 2.1, 
    suffix: 's',
    subtext: 'Launch control active'
  },
  { 
    icon: Timer, 
    label: 'Fastest Lap', 
    value: 1.20, 
    suffix: '.236',
    decimals: 3,
    subtext: 'Spa-Francorchamps'
  },
]

export function Performance() {
  const sectionRef = useRef<HTMLElement>(null)
  const titleRef = useRef<HTMLHeadingElement>(null)
  const gridRef = useRef<HTMLDivElement>(null)
  const triggersRef = useRef<ScrollTrigger[]>([])

  useEffect(() => {
    const section = sectionRef.current
    const title = titleRef.current
    const grid = gridRef.current
    if (!section || !title || !grid) return

    // Title reveal
    const st1 = ScrollTrigger.create({
      trigger: title,
      start: 'top 80%',
      onEnter: () => {
        gsap.fromTo(title,
          { y: 60, opacity: 0 },
          { y: 0, opacity: 1, duration: 0.8, ease: 'expo.out' }
        )
      },
      once: true
    })
    triggersRef.current.push(st1)

    // Grid items stagger
    const cards = grid.querySelectorAll('.stat-card')
    const st2 = ScrollTrigger.create({
      trigger: grid,
      start: 'top 75%',
      onEnter: () => {
        gsap.fromTo(cards,
          { y: 80, opacity: 0, scale: 0.95 },
          { 
            y: 0, 
            opacity: 1, 
            scale: 1,
            duration: 0.6, 
            ease: 'expo.out',
            stagger: 0.1
          }
        )
      },
      once: true
    })
    triggersRef.current.push(st2)

    return () => {
      triggersRef.current.forEach(t => t.kill())
      triggersRef.current = []
    }
  }, [])

  return (
    <section 
      ref={sectionRef}
      id="performance"
      className="relative py-[var(--section-padding)] bg-apex-bg noise"
    >
      <div className="max-w-7xl mx-auto px-6">
        {/* Section Header */}
        <div className="mb-16">
          <span className="font-mono text-xs tracking-widest text-apex-accent uppercase mb-4 block">
            Telemetry Data
          </span>
          <h2 
            ref={titleRef}
            className="text-display font-display font-bold text-apex-text"
          >
            Engineering<br />
            <span className="text-apex-muted">Excellence</span>
          </h2>
        </div>

        {/* Stats Grid */}
        <div 
          ref={gridRef}
          className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
        >
          {stats.map((stat, index) => {
            const Icon = stat.icon
            return (
              <GlassCard 
                key={stat.label}
                className="stat-card group"
                glow="accent"
                intensity="medium"
              >
                <div className="flex items-start justify-between mb-6">
                  <div className="p-3 rounded-lg bg-apex-bg-2 group-hover:bg-apex-accent/10 transition-colors">
                    <Icon className="w-6 h-6 text-apex-accent" />
                  </div>
                  <span className="font-mono text-xs text-apex-muted">
                    {String(index + 1).padStart(2, '0')}
                  </span>
                </div>
                
                <div className="mb-2">
                  <span className="font-mono text-xs text-apex-muted uppercase tracking-wider">
                    {stat.label}
                  </span>
                </div>
                
                <div className="font-display text-4xl md:text-5xl font-bold text-apex-text mb-2">
                  <AnimatedCounter 
                    value={stat.value}
                    decimals={stat.decimals || 0}
                    suffix={stat.suffix}
                    duration={2500}
                  />
                </div>
                
                <p className="font-body text-sm text-apex-muted">
                  {stat.subtext}
                </p>
                
                {/* Animated progress bar */}
                <div className="mt-6 h-1 bg-apex-bg-2 rounded-full overflow-hidden">
                  <div 
                    className="h-full bg-gradient-to-r from-apex-accent to-apex-cyan rounded-full transition-all duration-1000 group-hover:w-full"
                    style={{ width: '0%' }}
                  />
                </div>
              </GlassCard>
            )
          })}
        </div>

        {/* Telemetry HUD */}
        <div className="mt-16 glass rounded-2xl p-6 md:p-8">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-4">
              <div className="w-3 h-3 rounded-full bg-green-500 animate-pulse" />
              <span className="font-mono text-sm text-apex-text">LIVE TELEMETRY</span>
            </div>
            <div className="flex items-center gap-8 font-mono text-xs text-apex-muted">
              <span>TIRE: <span className="text-apex-text">MEDIUM</span></span>
              <span>FUEL: <span className="text-apex-text">78.5%</span></span>
              <span>ERS: <span className="text-apex-text">CHARGING</span></span>
              <span>DRS: <span className="text-apex-accent">AVAILABLE</span></span>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
