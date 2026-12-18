import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { notificationService } from '@/services/notificationService'
import type { NotificacaoDTO } from '@/types/notification'

export const useNotificationStore = defineStore('notifications', () => {
  const items = ref<NotificacaoDTO[]>([])
  const isLoading = ref(false)
  const limiteBaixo = ref(10)
  const diasValidade = ref(3)

  const unreadCount = computed(() => items.value.filter((n) => !n.lida).length)

  async function fetchNotifications(incluirLidas = false): Promise<void> {
    isLoading.value = true
    try {
      const data = await notificationService.list({
        limite_baixo: limiteBaixo.value,
        dias_validade: diasValidade.value,
        incluir_lidas: incluirLidas,
      })
      items.value = data.notificacoes
    } finally {
      isLoading.value = false
    }
  }

  async function markAsRead(notificacaoId: string): Promise<void> {
    await notificationService.markAsRead(notificacaoId)
    items.value = items.value.map((n) => (n.id === notificacaoId ? { ...n, lida: true } : n))
  }

  async function markAllAsRead(): Promise<void> {
    await notificationService.markAllAsRead({
      limite_baixo: limiteBaixo.value,
      dias_validade: diasValidade.value,
    })
    items.value = items.value.map((n) => ({ ...n, lida: true }))
  }

  return {
    items,
    isLoading,
    limiteBaixo,
    diasValidade,
    unreadCount,
    fetchNotifications,
    markAsRead,
    markAllAsRead,
  }
})
