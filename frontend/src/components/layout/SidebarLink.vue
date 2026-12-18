<template>
  <router-link
    :to="to"
    class="group flex items-center justify-between rounded-2xl px-4 py-3 text-sm font-medium transition-all duration-200"
    :class="
      isActive
        ? 'border border-white/80 bg-white/80 text-purple-900 shadow-glass-sm dark:border-purple-300/30 dark:bg-purple-500/30 dark:text-white'
        : 'border border-transparent text-purple-950/85 hover:border-white/50 hover:bg-white/45 dark:text-purple-100/80 dark:hover:border-purple-300/20 dark:hover:bg-purple-800/35'
    "
  >
    <span class="flex items-center gap-3">
      <component :is="iconComponent" class="h-5 w-5 shrink-0" />
      <span>{{ text }}</span>
    </span>
    <span
      v-if="badge && badge > 0"
      class="rounded-full bg-purple-600 px-2 py-0.5 text-xs font-semibold text-white shadow-sm"
    >
      {{ badge }}
    </span>
  </router-link>
</template>

<script setup lang="ts">
import { computed, type Component } from 'vue'
import { useRoute } from 'vue-router'
import {
  BellIcon,
  ChartBarIcon,
  CubeIcon,
  ShoppingCartIcon,
  Squares2X2Icon,
} from '@heroicons/vue/24/outline'

type IconKey = 'dashboard' | 'produtos' | 'estoque' | 'checkout' | 'notificacoes'

const props = defineProps<{
  to: string
  icon: IconKey
  text: string
  badge?: number
}>()

const route = useRoute()

const iconMap: Record<IconKey, Component> = {
  dashboard: ChartBarIcon,
  produtos: CubeIcon,
  estoque: Squares2X2Icon,
  checkout: ShoppingCartIcon,
  notificacoes: BellIcon,
}

const iconComponent = computed(() => iconMap[props.icon])
const isActive = computed(() => route.path === props.to)
</script>
