<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div class="flex flex-wrap gap-2">
        <button
          v-for="filter in filters"
          :key="filter.value"
          type="button"
          class="rounded-full px-4 py-2 text-xs font-semibold transition-all"
          :class="
            currentFilter === filter.value
              ? 'bg-purple-600 text-white shadow-sm'
              : 'border border-white/70 bg-white/55 text-slate-700 hover:bg-white/80 dark:border-purple-300/20 dark:bg-purple-900/40 dark:text-purple-100'
          "
          @click="currentFilter = filter.value"
        >
          {{ filter.label }}
        </button>
      </div>

      <button
        v-if="notificationStore.unreadCount > 0"
        type="button"
        class="glass-btn-secondary !rounded-full !text-xs text-purple-700 dark:text-purple-200"
        @click="handleMarkAllRead"
      >
        <CheckIcon class="mr-1.5 h-4 w-4" />
        Marcar todas como lidas
      </button>
    </div>

    <div class="glass-panel overflow-hidden">
      <div class="border-b border-purple-200/50 px-5 py-4 dark:border-purple-300/15">
        <h2 class="text-base font-semibold text-slate-900 dark:text-purple-50">
          Alertas de Estoque e Validade ({{ filteredNotifications.length }})
        </h2>
      </div>

      <div
        v-if="filteredNotifications.length === 0"
        class="p-10 text-center text-sm text-slate-500 dark:text-purple-300/75"
      >
        Tudo em ordem! Nenhuma notificação pendente para este filtro.
      </div>

      <div v-else class="divide-y divide-purple-100/70 dark:divide-purple-300/10">
        <div
          v-for="notification in filteredNotifications"
          :key="notification.id"
          class="flex items-start justify-between gap-4 p-5 transition-colors hover:bg-white/40 dark:hover:bg-purple-800/20"
          :class="notification.lida ? 'opacity-65' : 'bg-purple-100/35 dark:bg-purple-800/20'"
        >
          <div class="flex items-start gap-3.5">
            <div
              class="flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl"
              :class="
                notification.tipo === 'validade'
                  ? 'bg-rose-100/90 text-rose-600 dark:bg-rose-500/20 dark:text-rose-200'
                  : 'bg-amber-100/90 text-amber-600 dark:bg-amber-500/20 dark:text-amber-200'
              "
            >
              <ClockIcon v-if="notification.tipo === 'validade'" class="h-5 w-5" />
              <ExclamationTriangleIcon v-else class="h-5 w-5" />
            </div>

            <div>
              <p class="font-semibold text-slate-900 dark:text-purple-50">
                {{ notification.titulo }}
              </p>
              <p class="mt-0.5 text-sm text-slate-600 dark:text-purple-200/80">
                {{ notification.mensagem }}
              </p>
            </div>
          </div>

          <button
            v-if="!notification.lida"
            type="button"
            class="glass-btn-secondary !rounded-full !p-2"
            title="Marcar como lida"
            @click="handleMarkRead(notification.id)"
          >
            <CheckIcon class="h-4 w-4 text-purple-600 dark:text-purple-200" />
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { CheckIcon, ClockIcon, ExclamationTriangleIcon } from '@heroicons/vue/24/outline'

import { extractErrorMessage } from '@/services/api'
import { useNotificationStore } from '@/stores/useNotificationStore'
import { useToastStore } from '@/stores/useToastStore'
import type { TipoNotificacao } from '@/types/notification'

const notificationStore = useNotificationStore()
const toastStore = useToastStore()

type FilterValue = 'all' | TipoNotificacao
const currentFilter = ref<FilterValue>('all')

const filters: Array<{ label: string; value: FilterValue }> = [
  { label: 'Todas', value: 'all' },
  { label: 'Baixo Estoque', value: 'baixo-estoque' },
  { label: 'Validade Próxima', value: 'validade' },
]

const filteredNotifications = computed(() => {
  if (currentFilter.value === 'all') return notificationStore.items
  return notificationStore.items.filter((n) => n.tipo === currentFilter.value)
})

const handleMarkRead = async (id: string): Promise<void> => {
  try {
    await notificationStore.markAsRead(id)
    toastStore.notify('Notificação marcada como lida', 'success')
  } catch (err) {
    toastStore.notify('Erro ao atualizar notificação', 'error', extractErrorMessage(err))
  }
}

const handleMarkAllRead = async (): Promise<void> => {
  try {
    await notificationStore.markAllAsRead()
    toastStore.notify('Todas as notificações foram marcadas como lidas', 'success')
  } catch (err) {
    toastStore.notify('Erro ao atualizar notificações', 'error', extractErrorMessage(err))
  }
}

onMounted(() => {
  void notificationStore.fetchNotifications()
})
</script>
