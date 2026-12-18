import { ref } from 'vue'
import { defineStore } from 'pinia'

import { WS_BASE_URL } from '@/services/api'
import { dashboardService } from '@/services/dashboardService'
import type { DashboardStatsDTO } from '@/types/dashboard'

export const useDashboardStore = defineStore('dashboard', () => {
  const stats = ref<DashboardStatsDTO>({
    total_produtos: 0,
    produtos_baixo_estoque: 0,
    saida_produtos: 0,
    atividades_recentes: [],
  })
  const isLoading = ref(false)
  const isRealtimeConnected = ref(false)

  let socket: WebSocket | null = null
  let reconnectTimer: ReturnType<typeof setTimeout> | null = null

  async function fetchStats(): Promise<void> {
    isLoading.value = true
    try {
      stats.value = await dashboardService.getStats()
    } finally {
      isLoading.value = false
    }
  }

  function connectRealtime(token: string | null): void {
    disconnectRealtime()
    if (!token || typeof WebSocket === 'undefined') return

    const url = `${WS_BASE_URL}/ws/dashboard?token=${encodeURIComponent(token)}`
    socket = new WebSocket(url)

    socket.onopen = () => {
      isRealtimeConnected.value = true
    }

    socket.onmessage = (event) => {
      try {
        const parsed = JSON.parse(event.data) as {
          type?: string
          data?: DashboardStatsDTO
        }
        if (parsed.type === 'DASHBOARD_STATS_UPDATE' && parsed.data) {
          stats.value = parsed.data
        }
      } catch {
        // ignore malformed frames
      }
    }

    socket.onclose = () => {
      isRealtimeConnected.value = false
      if (localStorage.getItem('token')) {
        reconnectTimer = setTimeout(() => connectRealtime(localStorage.getItem('token')), 5000)
      }
    }
  }

  function disconnectRealtime(): void {
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
    if (socket) {
      socket.onclose = null
      socket.close()
      socket = null
    }
    isRealtimeConnected.value = false
  }

  return {
    stats,
    isLoading,
    isRealtimeConnected,
    fetchStats,
    connectRealtime,
    disconnectRealtime,
  }
})
