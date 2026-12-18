<template>
  <div class="flex items-center justify-between gap-4">
    <div>
      <h2 class="text-lg font-semibold tracking-tight text-slate-900 dark:text-purple-50">
        {{ pageTitle }}
      </h2>
    </div>

    <div class="flex items-center gap-2 sm:gap-3">
      <button
        type="button"
        class="glass-btn-secondary !rounded-full !p-2"
        :title="themeStore.theme === 'light' ? 'Ativar Dark Glass' : 'Ativar Light Glass'"
        @click="themeStore.toggleTheme()"
      >
        <MoonIcon v-if="themeStore.theme === 'light'" class="h-5 w-5 text-purple-700" />
        <SunIcon v-else class="h-5 w-5 text-amber-300" />
      </button>

      <router-link
        to="/notificacoes"
        class="glass-btn-secondary relative !rounded-full !p-2"
        title="Notificações"
      >
        <BellIcon class="h-5 w-5 text-purple-700 dark:text-purple-200" />
        <span
          v-if="notificationStore.unreadCount > 0"
          class="absolute -right-0.5 -top-0.5 flex h-4 min-w-[1rem] items-center justify-center rounded-full bg-purple-600 px-1 text-[10px] font-bold text-white"
        >
          {{ notificationStore.unreadCount }}
        </span>
      </router-link>

      <div
        v-if="authStore.user"
        class="hidden items-center gap-2 rounded-full border border-white/70 bg-white/55 px-3 py-1.5 text-xs backdrop-blur-md sm:flex dark:border-purple-300/20 dark:bg-purple-900/40"
      >
        <span class="font-medium text-slate-700 dark:text-purple-100">
          {{ authStore.user.email }}
        </span>
        <span
          class="rounded-full bg-purple-500/20 px-2 py-0.5 font-semibold uppercase text-purple-700 dark:text-purple-200"
        >
          {{ authStore.user.role }}
        </span>
      </div>

      <button
        type="button"
        class="glass-btn-secondary !rounded-full !px-3 !py-1.5 text-xs text-rose-600 dark:text-rose-300"
        @click="handleLogout"
      >
        <ArrowRightOnRectangleIcon class="mr-1.5 h-4 w-4" />
        Sair
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  ArrowRightOnRectangleIcon,
  BellIcon,
  MoonIcon,
  SunIcon,
} from '@heroicons/vue/24/outline'

import { useAuthStore } from '@/stores/useAuthStore'
import { useDashboardStore } from '@/stores/useDashboardStore'
import { useNotificationStore } from '@/stores/useNotificationStore'
import { useThemeStore } from '@/stores/useThemeStore'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const dashboardStore = useDashboardStore()
const notificationStore = useNotificationStore()
const themeStore = useThemeStore()

const pageTitle = computed(() => (route.meta.title as string) || 'Mini Mercado Ideal')

const handleLogout = (): void => {
  dashboardStore.disconnectRealtime()
  authStore.logout()
  void router.push({ name: 'login' })
}
</script>
