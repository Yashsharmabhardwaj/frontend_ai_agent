import { create } from 'zustand'
import type { AppState } from '@/types'

export const useAppStore = create<AppState>((set) => ({
  currentSection: 'hero',
  isLoading: true,
  soundEnabled: false,
  setCurrentSection: (section) => set({ currentSection: section }),
  setLoading: (loading) => set({ isLoading: loading }),
  toggleSound: () => set((state) => ({ soundEnabled: !state.soundEnabled })),
}))
