import { useEffect, useRef, useState } from 'react'
import { useMousePosition } from '@/hooks/useMousePosition'

export function CustomCursor() {
  const { x, y } = useMousePosition()
  const cursorRef = useRef<HTMLDivElement>(null)
  const [isActive, setIsActive] = useState(false)
  const [isVisible, setIsVisible] = useState(false)

  useEffect(() => {
    // Only show custom cursor on desktop
    const isTouchDevice = window.matchMedia('(pointer: coarse)').matches
    if (isTouchDevice) return

    document.body.classList.add('custom-cursor')
    setIsVisible(true)

    const handleMouseEnter = () => setIsActive(true)
    const handleMouseLeave = () => setIsActive(false)

    const interactiveElements = document.querySelectorAll('a, button, [data-cursor="active"]')
    interactiveElements.forEach(el => {
      el.addEventListener('mouseenter', handleMouseEnter)
      el.addEventListener('mouseleave', handleMouseLeave)
    })

    return () => {
      document.body.classList.remove('custom-cursor')
      interactiveElements.forEach(el => {
        el.removeEventListener('mouseenter', handleMouseEnter)
        el.removeEventListener('mouseleave', handleMouseLeave)
      })
    }
  }, [])

  if (!isVisible) return null

  return (
    <div 
      ref={cursorRef}
      className={`cursor-apex ${isActive ? 'active' : ''}`}
      style={{
        left: x,
        top: y,
        transform: `translate(-50%, -50%)`,
      }}
    />
  )
}
