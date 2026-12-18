import api from '@/services/api'
import type { LoginPayload, RegisterPayload, TokenResponse, UserPublic } from '@/types/auth'

export const authService = {
  async login(payload: LoginPayload): Promise<TokenResponse> {
    const { data } = await api.post<TokenResponse>('/auth/login', payload)
    return data
  },

  async register(payload: RegisterPayload): Promise<UserPublic> {
    const { data } = await api.post<UserPublic>('/auth/register', payload)
    return data
  },

  async getMe(): Promise<UserPublic> {
    const { data } = await api.get<UserPublic>('/auth/me')
    return data
  },
}
