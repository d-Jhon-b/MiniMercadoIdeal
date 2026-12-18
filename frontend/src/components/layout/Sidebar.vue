<template>
  <div class="glass-sidebar flex h-full min-h-screen w-64 flex-col justify-between p-5">
    <div>
      <div class="mb-10 flex items-center gap-3 px-1">
        <div
          class="flex h-12 w-12 items-center justify-center rounded-2xl border border-white/75 bg-white/70 p-2 shadow-glass-sm dark:border-purple-300/20 dark:bg-purple-900/50"
        >
          <img src="@/assets/logo.svg" alt="Mini Mercado Ideal" class="h-8 w-8 dark:invert" />
        </div>
        <div>
          <h1 class="text-lg font-bold tracking-tight text-purple-950 dark:text-purple-50">
            Mini Mercado
          </h1>
          <p class="text-xs font-medium text-purple-800/80 dark:text-purple-300/80">
            Ideal • Estoque
          </p>
        </div>
      </div>

      <nav class="space-y-2">
        <SidebarLink to="/dashboard" icon="dashboard" text="Dashboard" @click="$emit('navigate')" />
        <SidebarLink to="/produtos" icon="produtos" text="Produtos" @click="$emit('navigate')" />
        <SidebarLink to="/estoque" icon="estoque" text="Estoque" @click="$emit('navigate')" />
        <SidebarLink to="/checkout" icon="checkout" text="Checkout" @click="$emit('navigate')" />
        <SidebarLink
          to="/notificacoes"
          icon="notificacoes"
          text="Notificações"
          :badge="notificationStore.unreadCount"
          @click="$emit('navigate')"
        />
      </nav>
    </div>

    <div
      class="rounded-2xl border border-white/60 bg-white/40 p-3.5 text-xs text-purple-950/80 backdrop-blur-md dark:border-purple-300/15 dark:bg-purple-900/35 dark:text-purple-200/80"
    >
      <p class="font-semibold">Liquid Glass UI v2.0</p>
      <p class="mt-0.5 opacity-80">FastAPI + NeonTech + Vue 3 TS</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import SidebarLink from '@/components/layout/SidebarLink.vue'
import { useNotificationStore } from '@/stores/useNotificationStore'

defineEmits<{ (e: 'navigate'): void }>()

const notificationStore = useNotificationStore()
</script>
