import { useEffect, useRef, useState } from 'react'
import { Menu, X, Volume2, VolumeX } from 'lucide-react'
import { useAppStore } from '@/store/appStore'
import { cn } from '@/lib/utils'

const navItems = [
  { id: 'hero', label: 'Home' },
  { id: 'performance', label: 'Performance' },
  { id: 'garage', label: 'Garage' },
  { id: 'drivers', label: 'Drivers' },
  { id: 'races', label: 'Races' },
]

export function Navigation() {
  const [isScrolled, setIsScrolled] = useState(false)
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false)
  const { currentSection, soundEnabled, toggleSound } = useAppStore()
  const navRef = useRef<HTMLElement>(null)

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 100)
    }

    window.addEventListener('scroll', handleScroll, { passive: true })
    return () => window.removeEventListener('scroll', handleScroll)
  }, [])

  const scrollToSection = (id: string) => {
    const element = document.getElementById(id)
    if (element) {
      element.scrollIntoView({ behavior: 'smooth' })
      setIsMobileMenuOpen(false)
    }
  }

  return (
    <>
      <nav 
        ref={navRef}
        className={cn(
          'fixed top-0 left-0 right-0 z-50 transition-all duration-500',
          isScrolled ? 'py-3' : 'py-6'
        )}
      >
        <div className={cn(
          'mx-auto max-w-7xl px-6 transition-all duration-500',
          isScrolled && 'glass rounded-full mx-4 md:mx-auto'
        )}>
          <div className="flex items-center justify-between">
            {/* Logo */}
            <button 
              onClick={() => scrollToSection('hero')}
              className="font-display text-xl font-bold tracking-tighter"
            >
              <span className="text-apex-accent">APX</span>
              <span className="text-apex-text"> MOTORSPORT</span>
            </button>

            {/* Desktop Navigation */}
            <div className="hidden md:flex items-center gap-8">
              {navItems.map((item) => (
                <button
                  key={item.id}
                  onClick={() => scrollToSection(item.id)}
                  className={cn(
                    'relative font-display text-sm tracking-wide transition-colors duration-300',
                    currentSection === item.id ? 'text-apex-accent' : 'text-apex-muted hover:text-apex-text'
                  )}
                >
                  {item.label}
                  {currentSection === item.id && (
                    <span className="absolute -bottom-1 left-0 right-0 h-[2px] bg-apex-accent" />
                  )}
                </button>
              ))}
            </div>

            {/* Actions */}
            <div className="flex items-center gap-4">
              <button
                onClick={toggleSound}
                className="p-2 text-apex-muted hover:text-apex-text transition-colors"
                title={soundEnabled ? 'Mute sound' : 'Enable sound'}
              >
                {soundEnabled ? <Volume2 size={20} /> : <VolumeX size={20} />}
              </button>

              {/* Mobile menu button */}
              <button
                onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
                className="md:hidden p-2 text-apex-text"
              >
                {isMobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
              </button>
            </div>
          </div>
        </div>
      </nav>

      {/* Mobile Menu */}
      <div className={cn(
        'fixed inset-0 z-40 glass-strong transition-all duration-500 md:hidden',
        isMobileMenuOpen ? 'opacity-100 pointer-events-auto' : 'opacity-0 pointer-events-none'
      )}>
        <div className="flex flex-col items-center justify-center h-full gap-8">
          {navItems.map((item, index) => (
            <button
              key={item.id}
              onClick={() => scrollToSection(item.id)}
              className="font-display text-3xl font-bold text-apex-text hover:text-apex-accent transition-colors"
              style={{ 
                transitionDelay: isMobileMenuOpen ? `${index * 100}ms` : '0ms',
                transform: isMobileMenuOpen ? 'translateY(0)' : 'translateY(20px)',
                opacity: isMobileMenuOpen ? 1 : 0,
              }}
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>
    </>
  )
}
