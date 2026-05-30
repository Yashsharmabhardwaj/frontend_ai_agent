import { useEffect, useState } from 'react'
import { useAppStore } from '@/store/appStore'

export function LoadingScreen() {
  const { isLoading, setLoading } = useAppStore()
  const [progress, setProgress] = useState(0)
  const [phase, setPhase] = useState<'init' | 'loading' | 'complete'>('init')

  useEffect(() => {
    const phases = [
      { progress: 0, duration: 500 },
      { progress: 30, duration: 800 },
      { progress: 60, duration: 1000 },
      { progress: 85, duration: 600 },
      { progress: 100, duration: 500 },
    ]

    let currentPhase = 0
    let timeout: NodeJS.Timeout

    const runPhase = () => {
      if (currentPhase >= phases.length) {
        setPhase('complete')
        timeout = setTimeout(() => setLoading(false), 800)
        return
      }

      setPhase('loading')
      setProgress(phases[currentPhase].progress)
      timeout = setTimeout(() => {
        currentPhase++
        runPhase()
      }, phases[currentPhase].duration)
    }

    timeout = setTimeout(runPhase, 300)

    return () => clearTimeout(timeout)
  }, [setLoading])

  if (!isLoading) return null

  return (
    <div className={`loading-screen transition-opacity duration-700 ${phase === 'complete' ? 'opacity-0' : 'opacity-100'}`}>
      <div className="text-center">
        <div className="font-display text-4xl md:text-6xl font-bold tracking-tighter mb-4">
          <span className="text-apex-accent">APX</span>
          <span className="text-apex-text"> MOTORSPORT</span>
        </div>
        <div className="font-mono text-apex-muted text-sm tracking-widest uppercase">
          Initializing Systems
        </div>
      </div>
      
      <div className="loading-bar">
        <div 
          className="loading-bar-fill"
          style={{ width: `${progress}%` }}
        />
      </div>
      
      <div className="font-mono text-apex-muted text-xs tracking-wider">
        {progress.toString().padStart(3, '0')}%
      </div>
    </div>
  )
}
