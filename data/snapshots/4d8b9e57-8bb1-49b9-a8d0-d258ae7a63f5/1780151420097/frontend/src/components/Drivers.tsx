import { useEffect, useRef, useState } from 'react'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { GlassCard } from './ui/GlassCard'
import { AnimatedCounter } from './ui/AnimatedCounter'
import { Flag, Trophy, Timer, TrendingUp } from 'lucide-react'

gsap.registerPlugin(ScrollTrigger)

const drivers = [
  {
    id: '1',
    name: 'Marcus Chen',
    number: 1,
    team: 'Apex Racing',
    nationality: 'Singapore',
    image: 'https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=800&auto=format&fit=crop',
    stats: { championships: 3, wins: 24, podiums: 58, poles: 31 },
    quote: "Speed is nothing without precision. Every lap is a conversation with the limit."
  },
  {
    id: '2',
    name: 'Elena Volkov',
    number: 5,
    team: 'Apex Racing',
    nationality: 'Russia',
    image: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=800&auto=format&fit=crop',
    stats: { championships: 1, wins: 12, podiums: 34, poles: 18 },
    quote: "The car tells you what it needs. You just have to listen."
  },
  {
    id: '3',
    name: 'Lewis Okonkwo',
    number: 44,
    team: 'Apex Racing',
    nationality: 'Nigeria',
    image: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=800&auto=format&fit=crop',
    stats: { championships: 0, wins: 3, podiums: 11, poles: 4 },
    quote: "Every setback is data. Every victory is validation."
  },
  {
    id: '4',
    name: 'Sophia Andersson',
    number: 77,
    team: 'Apex Racing',
    nationality: 'Sweden',
    image: 'https://images.unsplash.com/photo-1531746020798-e6953c6e8e04?w=800&auto=format&fit=crop',
    stats: { championships: 0, wins: 1, podiums: 7, poles: 2 },
    quote: "Racing is physics applied with courage."
  }
]

export function Drivers() {
  const sectionRef = useRef<HTMLElement>(null)
  const [activeDriver, setActiveDriver] = useState(0)
  const triggersRef = useRef<ScrollTrigger[]>([])

  useEffect(() => {
    const section = sectionRef.current
    if (!section) return

    const st = ScrollTrigger.create({
      trigger: section,
      start: 'top 60%',
      onEnter: () => {
        gsap.fromTo('.driver-card',
          { y: 100, opacity: 0 },
          { y: 0, opacity: 1, duration: 0.8, ease: 'expo.out', stagger: 0.15 }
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

  const currentDriver = drivers[activeDriver]

  return (
    <section 
      ref={sectionRef}
      id="drivers"
      className="relative py-[var(--section-padding)] bg-apex-bg"
    >
      <div className="max-w-7xl mx-auto px-6">
        {/* Header */}
        <div className="mb-16">
          <span className="font-mono text-xs tracking-widest text-apex-accent uppercase mb-4 block">
            Team Apex
          </span>
          <h2 className="text-display font-display font-bold text-apex-text mb-4">
            The Drivers
          </h2>
          <p className="max-w-2xl font-body text-apex-muted text-lg">
            Elite athletes pushing the boundaries of human performance. 
            Masters of machine and mind.
          </p>
        </div>

        {/* Driver Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-16">
          {/* Featured Driver */}
          <div className="relative h-[500px] lg:h-[600px] rounded-2xl overflow-hidden group">
            <img 
              src={currentDriver.image}
              alt={currentDriver.name}
              className="absolute inset-0 w-full h-full object-cover transition-transform duration-700 group-hover:scale-105"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-apex-bg via-apex-bg/50 to-transparent" />
            
            <div className="absolute bottom-0 left-0 right-0 p-8">
              <div className="flex items-center gap-4 mb-4">
                <span className="font-display text-6xl font-bold text-apex-accent">
                  {currentDriver.number}
                </span>
                <div>
                  <h3 className="font-display text-2xl font-bold text-apex-text">
                    {currentDriver.name}
                  </h3>
                  <p className="font-mono text-sm text-apex-muted flex items-center gap-2">
                    <Flag className="w-4 h-4" />
                    {currentDriver.nationality}
                  </p>
                </div>
              </div>
              <p className="font-body text-apex-text italic max-w-md">
                "{currentDriver.quote}"
              </p>
            </div>
          </div>

          {/* Stats & Selector */}
          <div className="flex flex-col gap-6">
            {/* Stats Grid */}
            <GlassCard intensity="high" className="flex-1">
              <div className="grid grid-cols-2 gap-6">
                <div>
                  <div className="flex items-center gap-2 mb-2">
                    <Trophy className="w-4 h-4 text-apex-accent" />
                    <span className="font-mono text-xs text-apex-muted uppercase">Championships</span>
                  </div>
                  <div className="font-display text-4xl font-bold text-apex-text">
                    <AnimatedCounter value={currentDriver.stats.championships} />
                  </div>
                </div>
                <div>
                  <div className="flex items-center gap-2 mb-2">
                    <TrendingUp className="w-4 h-4 text-apex-cyan" />
                    <span className="font-mono text-xs text-apex-muted uppercase">Wins</span>
                  </div>
                  <div className="font-display text-4xl font-bold text-apex-text">
                    <AnimatedCounter value={currentDriver.stats.wins} />
                  </div>
                </div>
                <div>
                  <div className="flex items-center gap-2 mb-2">
                    <Timer className="w-4 h-4 text-apex-accent" />
                    <span className="font-mono text-xs text-apex-muted uppercase">Podiums</span>
                  </div>
                  <div className="font-display text-4xl font-bold text-apex-text">
                    <AnimatedCounter value={currentDriver.stats.podiums} />
                  </div>
                </div>
                <div>
                  <div className="flex items-center gap-2 mb-2">
                    <Flag className="w-4 h-4 text-apex-cyan" />
                    <span className="font-mono text-xs text-apex-muted uppercase">Poles</span>
                  </div>
                  <div className="font-display text-4xl font-bold text-apex-text">
                    <AnimatedCounter value={currentDriver.stats.poles} />
                  </div>
                </div>
              </div>
            </GlassCard>

            {/* Driver Selector */}
            <div className="grid grid-cols-4 gap-3">
              {drivers.map((driver, index) => (
                <button
                  key={driver.id}
                  onClick={() => setActiveDriver(index)}
                  className={`relative aspect-square rounded-lg overflow-hidden transition-all duration-300 ${
                    activeDriver === index ? 'ring-2 ring-apex-accent scale-105' : 'opacity-60 hover:opacity-100'
                  }`}
                >
                  <img 
                    src={driver.image}
                    alt={driver.name}
                    className="w-full h-full object-cover"
                  />
                  <div className="absolute inset-0 bg-apex-bg/60 flex items-center justify-center">
                    <span className="font-display font-bold text-apex-text">
                      {driver.number}
                    </span>
                  </div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
