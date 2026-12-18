<template>
  <div class="space-y-6">
    <div class="flex items-center justify-between">
      <p class="text-sm text-slate-600 dark:text-purple-200/80">
        Visão geral em tempo real do seu inventário
      </p>
      <span
        class="inline-flex items-center gap-2 rounded-full border border-white/70 bg-white/55 px-3 py-1 text-xs font-medium backdrop-blur-md dark:border-purple-300/20 dark:bg-purple-900/40"
      >
        <span
          class="h-2 w-2 rounded-full"
          :class="dashboardStore.isRealtimeConnected ? 'bg-emerald-500 animate-pulse' : 'bg-slate-400'"
        />
        {{ dashboardStore.isRealtimeConnected ? 'Tempo real ativo' : 'Sincronização REST' }}
      </span>
    </div>

    <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      <SummaryCard
        title="Total de Produtos"
        :value="dashboardStore.stats.total_produtos"
        :icon="CubeIcon"
        accent-class="bg-blue-100/80 text-blue-600 dark:bg-blue-500/20 dark:text-blue-300"
        subtitle="Itens ativos no catálogo"
        @click="navigateTo('/produtos')"
      />
      <SummaryCard
        title="Baixo Estoque"
        :value="dashboardStore.stats.produtos_baixo_estoque"
        :icon="ExclamationTriangleIcon"
        accent-class="bg-amber-100/80 text-amber-600 dark:bg-amber-500/20 dark:text-amber-300"
        subtitle="Abaixo ou no limite mínimo"
        @click="navigateTo('/estoque')"
      />
      <SummaryCard
        title="Saída de Produtos"
        :value="dashboardStore.stats.saida_produtos"
        :icon="ArrowUpTrayIcon"
        accent-class="bg-emerald-100/80 text-emerald-600 dark:bg-emerald-500/20 dark:text-emerald-300"
        subtitle="Unidades movimentadas"
        @click="navigateTo('/checkout')"
      />
    </div>

    <div class="glass-panel overflow-hidden">
      <div
        class="flex flex-col justify-between gap-4 border-b border-purple-200/50 p-5 sm:flex-row sm:items-center dark:border-purple-300/15"
      >
        <h3 class="text-base font-semibold text-slate-900 dark:text-purple-50">
          Atividade Recente
        </h3>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Filtrar atividades..."
          class="glass-input max-w-xs !py-1.5 text-xs"
        />
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left text-sm">
          <thead>
            <tr
              class="border-b border-purple-200/50 bg-white/35 text-xs uppercase text-slate-500 dark:border-purple-300/15 dark:bg-purple-900/30 dark:text-purple-300/80"
            >
              <th class="px-5 py-3">Tipo</th>
              <th class="px-5 py-3">Descrição</th>
              <th class="px-5 py-3">Qtd.</th>
              <th class="px-5 py-3">Data/Hora</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-purple-100/70 dark:divide-purple-300/10">
            <tr v-if="paginatedActivities.length === 0">
              <td colspan="4" class="px-5 py-8 text-center text-slate-500 dark:text-purple-300/70">
                Nenhuma atividade registrada ainda.
              </td>
            </tr>
            <tr
              v-for="item in paginatedActivities"
              :key="item.id"
              class="transition-colors hover:bg-white/40 dark:hover:bg-purple-800/20"
            >
              <td class="whitespace-nowrap px-5 py-3.5">
                <span
                  :class="activityBadge(item.tipo)"
                  class="rounded-full px-2.5 py-0.5 text-xs font-medium"
                >
                  {{ item.tipo }}
                </span>
              </td>
              <td class="px-5 py-3.5 text-slate-800 dark:text-purple-100">{{ item.descricao }}</td>
              <td class="px-5 py-3.5 font-medium">{{ item.quantidade }}</td>
              <td class="whitespace-nowrap px-5 py-3.5 text-xs text-slate-500 dark:text-purple-300/75">
                {{ formatTimestamp(item.data_hora) }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div
        v-if="totalPages > 1"
        class="flex items-center justify-between border-t border-purple-200/50 px-5 py-3.5 text-xs dark:border-purple-300/15"
      >
        <span class="text-slate-600 dark:text-purple-300/80">
          Página {{ currentPage }} de {{ totalPages }} ({{ filteredActivities.length }} registros)
        </span>
        <div class="flex gap-1.5">
          <button
            v-for="page in totalPages"
            :key="page"
            type="button"
            class="rounded-lg px-2.5 py-1 font-medium transition-colors"
            :class="
              currentPage === page
                ? 'bg-purple-600 text-white shadow-sm'
                : 'border border-white/70 bg-white/50 text-slate-700 hover:bg-white/80 dark:border-purple-300/20 dark:bg-purple-900/40 dark:text-purple-200'
            "
            @click="currentPage = page"
          >
            {{ page }}
          </button>
        </div>
      </div>
    </div>

    <div class="grid grid-cols-1 gap-4 md:grid-cols-2">
      <ActionCard
        title="Adicionar Novo Produto"
        description="Cadastro manual ou importação de Nota Fiscal PDF"
        :icon="PlusIcon"
        accent-class="bg-purple-200/80 text-purple-700 dark:bg-purple-500/25 dark:text-purple-200"
        @click="navigateTo('/produtos')"
      />
      <ActionCard
        title="Gerenciar Estoque"
        description="Consultar validade, ajustar quantidades e editar itens"
        :icon="PencilSquareIcon"
        accent-class="bg-blue-200/80 text-blue-700 dark:bg-blue-500/25 dark:text-blue-200"
        @click="navigateTo('/estoque')"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import {
  ArrowUpTrayIcon,
  CubeIcon,
  ExclamationTriangleIcon,
  PencilSquareIcon,
  PlusIcon,
} from '@heroicons/vue/24/outline'

import ActionCard from '@/components/ui/Dashboard/ActionCard.vue'
import SummaryCard from '@/components/ui/Dashboard/SummaryCard.vue'
import { useAuthStore } from '@/stores/useAuthStore'
import { useDashboardStore } from '@/stores/useDashboardStore'
import type { TipoAtividade } from '@/types/dashboard'

const router = useRouter()
const authStore = useAuthStore()
const dashboardStore = useDashboardStore()

const searchQuery = ref('')
const currentPage = ref(1)
const itemsPerPage = 10

const filteredActivities = computed(() => {
  const list = dashboardStore.stats.atividades_recentes
  if (!searchQuery.value.trim()) return list
  const q = searchQuery.value.toLowerCase()
  return list.filter(
    (item) => item.descricao.toLowerCase().includes(q) || item.tipo.toLowerCase().includes(q),
  )
})

const totalPages = computed(() => Math.max(1, Math.ceil(filteredActivities.value.length / itemsPerPage)))

const paginatedActivities = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage
  return filteredActivities.value.slice(start, start + itemsPerPage)
})

watch(searchQuery, () => {
  currentPage.value = 1
})

const navigateTo = (path: string): void => {
  void router.push(path)
}

const activityBadge = (tipo: TipoAtividade): string => {
  const map: Record<TipoAtividade, string> = {
    Adição: 'bg-emerald-100/85 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-200',
    Atualização: 'bg-blue-100/85 text-blue-700 dark:bg-blue-500/20 dark:text-blue-200',
    Saída: 'bg-purple-100/85 text-purple-700 dark:bg-purple-500/20 dark:text-purple-200',
    Alerta: 'bg-amber-100/85 text-amber-700 dark:bg-amber-500/20 dark:text-amber-200',
    Exclusão: 'bg-rose-100/85 text-rose-700 dark:bg-rose-500/20 dark:text-rose-200',
  }
  return map[tipo] || 'bg-slate-100 text-slate-700'
}

const formatTimestamp = (value?: string | null): string => {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString('pt-BR')
}

onMounted(async () => {
  await dashboardStore.fetchStats()
  dashboardStore.connectRealtime(authStore.token)
})

onUnmounted(() => {
  dashboardStore.disconnectRealtime()
})
</script>
