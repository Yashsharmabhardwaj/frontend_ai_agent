import { useEffect, useRef, useState } from 'react'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { GlassCard } from './ui/GlassCard'
import { Play, Calendar, MapPin, Clock, ChevronRight } from 'lucide-react'

gsap.registerPlugin(ScrollTrigger)

const races = [
  {
    id: '1',
    name: 'Monaco Grand Prix',
    circuit: 'Circuit de Monaco',
    date: '2024-05-26',
    status: 'completed',
    result: { position: 1, driver: 'Marcus Chen' },
    image: 'https://images.unsplash.com/photo-1568605117036-5fe5e7bab0b7?w=800&auto=format&fit=crop'
  },
  {
    id: '2',
    name: 'British Grand Prix',
    circuit: 'Silverstone Circuit',
    date: '2024-07-07',
    status: 'completed',
    result: { position: 2, driver: 'Elena Volkov' },
    image: 'https://images.unsplash.com/photo-1541447270888-83e8494f9c08?w=800&auto=format&fit=crop'
  },
  {
    id: '3',
    name: 'Italian Grand Prix',
    circuit: 'Autodromo Nazionale Monza',
    date: '2024-09-01',
    status: 'upcoming',
    image: 'https://images.unsplash.com/photo-1568605114967-8130f3a36994?w=800&auto=format&fit=crop'
  },
  {
    id: '4',
    name: 'Singapore Grand Prix',
    circuit: 'Marina Bay Street Circuit',
    date: '2024-09-22',
    status: 'upcoming',
    image: 'https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?w=800&auto=format&fit=crop'
  }
]

export function Races() {
  const sectionRef = useRef<HTMLElement>(null)
  const [hoveredRace, setHoveredRace] = useState<string | null>(null)
  const triggersRef = useRef<ScrollTrigger[]>([])

  useEffect(() => {
    const section = sectionRef.current
    if (!section) return

    const st = ScrollTrigger.create({
      trigger: section,
      start: 'top 70%',
      onEnter: () => {
        gsap.fromTo('.race-card',
          { y: 80, opacity: 0, scale: 0.95 },
          { y: 0, opacity: 1, scale: 1, duration: 0.6, ease: 'expo.out', stagger: 0.1 }
        )
      },
      once: true
    })
    triggersRef.current.push(st)

    return () => {
      triggersRef.current.forEach(t => t.kill())
      triggersRef.current = []
    }
  }, [])

  return (
    <section 
      ref={sectionRef}
      id="races"
      className="relative py-[var(--section-padding)] bg-apex-bg noise"
    >
      <div className="max-w-7xl mx-auto px-6">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-end justify-between mb-12">
          <div>
            <span className="font-mono text-xs tracking-widest text-apex-accent uppercase mb-4 block">
              2024 Season
            </span>
            <h2 className="text-display font-display font-bold text-apex-text">
              Race Calendar
            </h2>
          </div>
          <button className="mt-4 md:mt-0 flex items-center gap-2 font-mono text-sm text-apex-muted hover:text-apex-text transition-colors">
            View Full Schedule
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>

        {/* Race Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {races.map((race) => (
            <GlassCard 
              key={race.id}
              className="race-card group relative overflow-hidden"
              intensity="medium"
              glow={hoveredRace === race.id ? 'accent' : 'none'}
              onMouseEnter={() => setHoveredRace(race.id)}
              onMouseLeave={() => setHoveredRace(null)}
            >
              {/* Background Image */}
              <div className="absolute inset-0 z-0">
                <img 
                  src={race.image}
                  alt={race.name}
                  className="w-full h-full object-cover opacity-30 group-hover:opacity-40 transition-opacity duration-500"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-apex-bg via-apex-bg/80 to-transparent" />
              </div>

              <div className="relative z-10">
                {/* Status Badge */}
                <div className="flex items-center justify-between mb-6">
                  <span className={`
                    px-3 py-1 rounded-full font-mono text-xs uppercase tracking-wider
                    ${race.status === 'completed' 
                      ? 'bg-green-500/20 text-green-400' 
                      : 'bg-apex-accent/20 text-apex-accent'}
                  `}>
                    {race.status}
                  </span>
                  {race.status === 'completed' && race.result && (
                    <span className="font-mono text-xs text-apex-muted">
                      P{race.result.position} • {race.result.driver}
                    </span>
                  )}
                </div>

                {/* Race Info */}
                <h3 className="font-display text-2xl font-bold text-apex-text mb-2">
                  {race.name}
                </h3>
                <div className="flex items-center gap-2 text-apex-muted mb-4">
                  <MapPin className="w-4 h-4" />
                  <span className="font-body text-sm">{race.circuit}</span>
                </div>

                {/* Date & Action */}
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-4 font-mono text-sm">
                    <span className="flex items-center gap-2 text-apex-text">
                      <Calendar className="w-4 h-4 text-apex-accent" />
                      {new Date(race.date).toLocaleDateString('en-US', { 
                        month: 'short', 
                        day: 'numeric' 
                      })}
                    </span>
                    <span className="flex items-center gap-2 text-apex-muted">
                      <Clock className="w-4 h-4" />
                      15:00
                    </span>
                  </div>

                  <button className={`
                    p-3 rounded-full transition-all duration-300
                    ${race.status === 'completed' 
                      ? 'bg-apex-bg-2 hover:bg-apex-accent group-hover:bg-apex-accent' 
                      : 'bg-apex-accent hover:bg-apex-accent-dim'}
                  `}>
                    <Play className="w-4 h-4 text-apex-text ml-0.5" />
                  </button>
                </div>
              </div>
            </GlassCard>
          ))}
        </div>

        {/* Live Race Banner */}
        <div className="mt-12 glass rounded-2xl p-6 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="relative">
              <span className="absolute inset-0 rounded-full bg-apex-accent animate-ping" />
              <span className="relative block w-3 h-3 rounded-full bg-apex-accent" />
            </div>
            <div>
              <span className="font-mono text-xs text-apex-accent uppercase tracking-wider">Live Now</span>
              <h4 className="font-display font-bold text-apex-text">Belgian Grand Prix - FP3</h4>
            </div>
          </div>
          <button className="flex items-center gap-2 px-6 py-3 bg-apex-accent text-apex-bg font-display font-medium rounded-lg hover:bg-apex-accent-dim transition-colors">
            <Play className="w-4 h-4 fill-current" />
            Watch Live
          </button>
        </div>
      </div>
    </section>
  )
}
