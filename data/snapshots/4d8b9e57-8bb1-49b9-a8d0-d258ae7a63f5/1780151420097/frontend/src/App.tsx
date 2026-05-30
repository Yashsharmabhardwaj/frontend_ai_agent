import { useEffect } from 'react'
import { useLenis } from '@/hooks/useLenis'
import { useAppStore } from '@/store/appStore'
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

// Components
import { CustomCursor } from '@/components/CustomCursor'
import { LoadingScreen } from '@/components/LoadingScreen'
import { Navigation } from '@/components/Navigation'
import { Hero } from '@/components/Hero'
import { Performance } from '@/components/Performance'
import { Garage } from '@/components/Garage'
import { Drivers } from '@/components/Drivers'
import { Races } from '@/components/Races'
import { Footer } from '@/components/Footer'

gsap.registerPlugin(ScrollTrigger)

function App() {
  const { setCurrentSection } = useAppStore()
  
  // Initialize smooth scrolling
  useLenis()

  // Track active section
  useEffect(() => {
    const sections = ['hero', 'performance', 'garage', 'drivers', 'races']
    
    sections.forEach((id) => {
      ScrollTrigger.create({
        trigger: `#${id}`,
        start: 'top center',
        end: 'bottom center',
        onEnter: () => setCurrentSection(id),
        onEnterBack: () => setCurrentSection(id),
      })
    })

    return () => {
      ScrollTrigger.getAll().forEach(st => st.kill())
    }
  }, [setCurrentSection])

  return (
    <div className="relative bg-apex-bg min-h-screen">
      <CustomCursor />
      <LoadingScreen />
      <Navigation />
      
      <main>
        <Hero />
        <Performance />
        <Garage />
        <Drivers />
        <Races />
      </main>
      
      <Footer />
    </div>
  )
}

export default App
