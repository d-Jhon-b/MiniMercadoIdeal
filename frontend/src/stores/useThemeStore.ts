import { ref } from 'vue'
import { defineStore } from 'pinia'

export type GlassTheme = 'light' | 'dark'

const THEME_STORAGE_KEY = 'minimercado-glass-theme'

export const useThemeStore = defineStore('theme', () => {
  const stored = localStorage.getItem(THEME_STORAGE_KEY)
  const theme = ref<GlassTheme>(stored === 'dark' ? 'dark' : 'light')

  function applyTheme(next: GlassTheme): void {
    theme.value = next
    localStorage.setItem(THEME_STORAGE_KEY, next)
    if (typeof document !== 'undefined') {
      document.documentElement.classList.toggle('dark', next === 'dark')
    }
  }

  function initTheme(): void {
    applyTheme(theme.value)
  }

  function toggleTheme(): void {
    applyTheme(theme.value === 'light' ? 'dark' : 'light')
  }

  return {
    theme,
    initTheme,
    toggleTheme,
    applyTheme,
  }
})
