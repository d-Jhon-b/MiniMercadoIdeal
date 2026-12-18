import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { authService } from '@/services/authService'
import { useAuthStore } from '@/stores/useAuthStore'
import { useThemeStore } from '@/stores/useThemeStore'

describe('useAuthStore', () => {
  beforeEach(() => {
    localStorage.clear()
    setActivePinia(createPinia())
    vi.restoreAllMocks()
  })

  it('persists token and user on successful login and clears on logout', async () => {
    vi.spyOn(authService, 'login').mockResolvedValue({
      access_token: 'jwt-token-123',
      token_type: 'bearer',
      usuario: {
        id: 1,
        email: 'admin@minimercado.com',
        role: 'admin',
        ativo: true,
      },
    })

    const store = useAuthStore()
    await store.login({ email: 'admin@minimercado.com', senha: 'Password123' })

    expect(store.isAuthenticated).toBe(true)
    expect(store.isAdmin).toBe(true)
    expect(localStorage.getItem('token')).toBe('jwt-token-123')
    expect(localStorage.getItem('user')).toContain('admin@minimercado.com')

    store.logout()
    expect(store.isAuthenticated).toBe(false)
    expect(localStorage.getItem('token')).toBeNull()
  })
})

describe('useThemeStore', () => {
  beforeEach(() => {
    localStorage.clear()
    document.documentElement.classList.remove('dark')
    setActivePinia(createPinia())
  })

  it('defaults to light liquid glass and toggles dark class on documentElement', () => {
    const themeStore = useThemeStore()
    themeStore.initTheme()

    expect(themeStore.theme).toBe('light')
    expect(document.documentElement.classList.contains('dark')).toBe(false)

    themeStore.toggleTheme()
    expect(themeStore.theme).toBe('dark')
    expect(document.documentElement.classList.contains('dark')).toBe(true)
  })
})
