import api from '@/services/api'
import type { DashboardStatsDTO } from '@/types/dashboard'

export const dashboardService = {
  async getStats(limit = 100): Promise<DashboardStatsDTO> {
    const { data } = await api.get<DashboardStatsDTO>('/dashboard/stats', { params: { limit } })
    return data
  },
}
