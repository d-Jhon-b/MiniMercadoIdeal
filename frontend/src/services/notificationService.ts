import api from '@/services/api'
import type { NotificacaoListResponse } from '@/types/notification'

export const notificationService = {
  async list(params?: {
    limite_baixo?: number
    dias_validade?: number
    incluir_lidas?: boolean
  }): Promise<NotificacaoListResponse> {
    const { data } = await api.get<NotificacaoListResponse>('/notificacoes', { params })
    return data
  },

  async markAsRead(notificacaoId: string): Promise<void> {
    await api.post(`/notificacoes/${encodeURIComponent(notificacaoId)}/lida`)
  },

  async markAllAsRead(params?: { limite_baixo?: number; dias_validade?: number }): Promise<number> {
    const { data } = await api.post<{ marcadas: number }>(
      '/notificacoes/marcar-todas-lidas',
      null,
      { params },
    )
    return data.marcadas
  },
}
