<template>
  <div class="flex min-h-screen">
    <div
      v-if="isSidebarOpen"
      class="fixed inset-0 z-40 bg-purple-950/35 backdrop-blur-sm transition-opacity lg:hidden"
      @click="toggleSidebar"
    />

    <aside
      :class="isSidebarOpen ? 'translate-x-0' : '-translate-x-full'"
      class="fixed inset-y-0 left-0 z-50 w-64 transform transition-transform duration-300 ease-out lg:static lg:translate-x-0"
    >
      <Sidebar @navigate="isSidebarOpen = false" />
    </aside>

    <div class="flex min-w-0 flex-1 flex-col">
      <header class="glass-navbar sticky top-0 z-30">
        <div class="flex h-16 items-center px-3 sm:px-6">
          <HamburgerButton
            :is-open="isSidebarOpen"
            class="mr-2 lg:hidden"
            @toggle="toggleSidebar"
          />
          <div class="flex-1">
            <Navbar />
          </div>
        </div>
      </header>

      <main class="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'

import HamburgerButton from '@/components/layout/HamburgerButton.vue'
import Navbar from '@/components/layout/Navbar.vue'
import Sidebar from '@/components/layout/Sidebar.vue'
import { useNotificationStore } from '@/stores/useNotificationStore'

const isSidebarOpen = ref(false)
const notificationStore = useNotificationStore()

const toggleSidebar = (): void => {
  isSidebarOpen.value = !isSidebarOpen.value
}

onMounted(() => {
  void notificationStore.fetchNotifications()
})
</script>
