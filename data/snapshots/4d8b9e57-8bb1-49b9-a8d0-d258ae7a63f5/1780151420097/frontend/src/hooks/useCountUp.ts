import { useEffect, useRef, useState } from 'react'

export function useCountUp(
  target: number,
  duration: number = 2000,
  startOnMount: boolean = false
) {
  const [count, setCount] = useState(0)
  const [isAnimating, setIsAnimating] = useState(false)
  const frameRef = useRef<number>()
  const startTimeRef = useRef<number>()

  const start = () => {
    if (isAnimating) return
    setIsAnimating(true)
    startTimeRef.current = undefined
  }

  useEffect(() => {
    if (!isAnimating) return

    const animate = (timestamp: number) => {
      if (!startTimeRef.current) startTimeRef.current = timestamp
      const progress = Math.min((timestamp - startTimeRef.current) / duration, 1)
      
      // Ease out expo
      const easeOutExpo = progress === 1 ? 1 : 1 - Math.pow(2, -10 * progress)
      setCount(Math.floor(target * easeOutExpo))

      if (progress < 1) {
        frameRef.current = requestAnimationFrame(animate)
      } else {
        setIsAnimating(false)
      }
    }

    frameRef.current = requestAnimationFrame(animate)

    return () => {
      if (frameRef.current) cancelAnimationFrame(frameRef.current)
    }
  }, [isAnimating, target, duration])

  useEffect(() => {
    if (startOnMount) start()
  }, [startOnMount])

  return { count, start, isAnimating }
}
