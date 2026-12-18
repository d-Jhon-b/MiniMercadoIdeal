export type UserRole = 'admin' | 'operador'

export interface UserPublic {
  id: number
  email: string
  role: UserRole
  ativo: boolean
  criado_em?: string | null
  atualizado_em?: string | null
}

export interface LoginPayload {
  email: string
  senha: string
}

export interface RegisterPayload {
  email: string
  senha: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  usuario: UserPublic
}
