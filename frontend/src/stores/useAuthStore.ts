import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { extractErrorMessage } from '@/services/api'
import { authService } from '@/services/authService'
import type { LoginPayload, RegisterPayload, UserPublic } from '@/types/auth'

const TOKEN_KEY = 'token'
const USER_KEY = 'user'

function readStoredUser(): UserPublic | null {
  try {
    const raw = localStorage.getItem(USER_KEY)
    return raw ? (JSON.parse(raw) as UserPublic) : null
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem(TOKEN_KEY))
  const user = ref<UserPublic | null>(readStoredUser())
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  const isAuthenticated = computed(() => Boolean(token.value && user.value))
  const isAdmin = computed(() => user.value?.role === 'admin')

  function setSession(accessToken: string, usuario: UserPublic): void {
    token.value = accessToken
    user.value = usuario
    localStorage.setItem(TOKEN_KEY, accessToken)
    localStorage.setItem(USER_KEY, JSON.stringify(usuario))
  }

  function logout(): void {
    token.value = null
    user.value = null
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  }

  async function login(payload: LoginPayload): Promise<UserPublic> {
    isLoading.value = true
    error.value = null
    try {
      const response = await authService.login(payload)
      setSession(response.access_token, response.usuario)
      return response.usuario
    } catch (err) {
      error.value = extractErrorMessage(err, 'Email ou senha inválidos.')
      throw new Error(error.value)
    } finally {
      isLoading.value = false
    }
  }

  async function register(payload: RegisterPayload): Promise<UserPublic> {
    isLoading.value = true
    error.value = null
    try {
      return await authService.register(payload)
    } catch (err) {
      error.value = extractErrorMessage(err, 'Erro ao realizar cadastro.')
      throw new Error(error.value)
    } finally {
      isLoading.value = false
    }
  }

  async function hydrateSession(): Promise<void> {
    if (!token.value) return
    try {
      const me = await authService.getMe()
      user.value = me
      localStorage.setItem(USER_KEY, JSON.stringify(me))
    } catch {
      logout()
    }
  }

  return {
    token,
    user,
    isLoading,
    error,
    isAuthenticated,
    isAdmin,
    login,
    register,
    logout,
    hydrateSession,
  }
})
