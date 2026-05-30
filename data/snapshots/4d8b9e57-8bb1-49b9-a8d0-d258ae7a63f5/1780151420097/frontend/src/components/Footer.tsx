import { useEffect, useRef } from 'react'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { Twitter, Instagram, Youtube, Linkedin, ArrowUpRight } from 'lucide-react'

gsap.registerPlugin(ScrollTrigger)

const socialLinks = [
  { icon: Twitter, label: 'Twitter', href: '#' },
  { icon: Instagram, label: 'Instagram', href: '#' },
  { icon: Youtube, label: 'YouTube', href: '#' },
  { icon: Linkedin, label: 'LinkedIn', href: '#' },
]

const footerLinks = [
  { title: 'Experience', links: ['Garage', 'Drivers', 'Races', 'Telemetry'] },
  { title: 'Company', links: ['About', 'Careers', 'Press', 'Partners'] },
  { title: 'Support', links: ['Contact', 'FAQ', 'Privacy', 'Terms'] },
]

export function Footer() {
  const footerRef = useRef<HTMLElement>(null)
  const triggersRef = useRef<ScrollTrigger[]>([])

  useEffect(() => {
    const footer = footerRef.current
    if (!footer) return

    const st = ScrollTrigger.create({
      trigger: footer,
      start: 'top 90%',
      onEnter: () => {
        gsap.fromTo('.footer-content',
          { y: 60, opacity: 0 },
          { y: 0, opacity: 1, duration: 0.8, ease: 'expo.out', stagger: 0.1 }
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
    <footer 
      ref={footerRef}
      className="relative bg-apex-bg-2 pt-24 pb-12 overflow-hidden"
    >
      {/* Marquee */}
      <div className="absolute top-0 left-0 right-0 overflow-hidden py-4 border-b border-apex-border/30">
        <div className="flex animate-marquee whitespace-nowrap">
          {[...Array(10)].map((_, i) => (
            <span key={i} className="mx-8 font-display text-4xl text-apex-text/10 font-bold">
              APX MOTORSPORT • FORMULA 1 • SPEED • PRECISION • EXCELLENCE •
            </span>
          ))}
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-6">
        <div className="footer-content grid grid-cols-1 lg:grid-cols-4 gap-12 mb-16">
          {/* Brand */}
          <div className="lg:col-span-1">
            <div className="font-display text-2xl font-bold mb-4">
              <span className="text-apex-accent">APX</span>
              <span className="text-apex-text"> MOTORSPORT</span>
            </div>
            <p className="font-body text-apex-muted text-sm leading-relaxed mb-6">
              Pushing the boundaries of speed, technology, and human performance. 
              The future of Formula 1, today.
            </p>
            
            {/* Social Links */}
            <div className="flex gap-3">
              {socialLinks.map((social) => {
                const Icon = social.icon
                return (
                  <a
                    key={social.label}
                    href={social.href}
                    className="p-3 rounded-lg bg-apex-bg border border-apex-border/30 text-apex-muted hover:text-apex-accent hover:border-apex-accent transition-all duration-300 group"
                    aria-label={social.label}
                  >
                    <Icon className="w-4 h-4 group-hover:scale-110 transition-transform" />
                  </a>
                )
              })}
            </div>
          </div>

          {/* Links */}
          {footerLinks.map((group) => (
            <div key={group.title}>
              <h4 className="font-display font-medium text-apex-text mb-4">
                {group.title}
              </h4>
              <ul className="space-y-3">
                {group.links.map((link) => (
                  <li key={link}>
                    <a 
                      href={`#${link.toLowerCase()}`}
                      className="font-body text-sm text-apex-muted hover:text-apex-text transition-colors inline-flex items-center gap-1 group"
                    >
                      {link}
                      <ArrowUpRight className="w-3 h-3 opacity-0 -translate-y-1 translate-x-1 group-hover:opacity-100 group-hover:translate-y-0 group-hover:translate-x-0 transition-all" />
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        {/* Newsletter */}
        <div className="footer-content glass rounded-2xl p-8 mb-12">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6">
            <div>
              <h4 className="font-display text-xl font-bold text-apex-text mb-2">
                Stay in the Fast Lane
              </h4>
              <p className="font-body text-sm text-apex-muted">
                Race updates, exclusive content, and behind-the-scenes access.
              </p>
            </div>
            <form className="flex gap-3 w-full md:w-auto">
              <input
                type="email"
                placeholder="Enter your email"
                className="flex-1 md:w-64 px-4 py-3 bg-apex-bg border border-apex-border/30 rounded-lg font-body text-sm text-apex-text placeholder:text-apex-muted focus:outline-none focus:border-apex-accent transition-colors"
              />
              <button 
                type="submit"
                className="px-6 py-3 bg-apex-accent text-apex-bg font-display font-medium rounded-lg hover:bg-apex-accent-dim transition-colors"
              >
                Subscribe
              </button>
            </form>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="footer-content flex flex-col md:flex-row items-center justify-between gap-4 pt-8 border-t border-apex-border/30">
          <p className="font-mono text-xs text-apex-muted">
            © 2024 APX Motorsport. All rights reserved.
          </p>
          <div className="flex items-center gap-6 font-mono text-xs text-apex-muted">
            <span>Designed for speed</span>
            <span className="w-1 h-1 rounded-full bg-apex-accent" />
            <span>Built with precision</span>
          </div>
        </div>
      </div>

      {/* CSS for marquee */}
      <style>{`
        @keyframes marquee {
          0% { transform: translateX(0); }
          100% { transform: translateX(-50%); }
        }
        .animate-marquee {
          animation: marquee 30s linear infinite;
        }
      `}</style>
    </footer>
  )
}
