import axios, { type AxiosError } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
export const WS_BASE_URL =
  import.meta.env.VITE_WS_URL || API_BASE_URL.replace(/^http/, 'ws')

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

export function extractErrorMessage(error: unknown, fallback = 'Erro inesperado na requisição.'): string {
  const axiosErr = error as AxiosError<{ detail?: string }>
  if (axiosErr?.response?.data?.detail) {
    return axiosErr.response.data.detail
  }
  if (error instanceof Error && error.message) {
    return error.message
  }
  return fallback
}

export default api
