import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatTime(ms: number): string {
  const seconds = Math.floor(ms / 1000)
  const millis = ms % 1000
  return `${seconds}.${millis.toString().padStart(3, '0')}`
}

export function formatLapTime(seconds: number): string {
  const mins = Math.floor(seconds / 60)
  const secs = (seconds % 60).toFixed(3)
  return `${mins}:${secs.padStart(6, '0')}`
}

export function lerp(start: number, end: number, factor: number): number {
  return start + (end - start) * factor
}
