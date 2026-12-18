<template>
  <div
    class="fixed inset-0 z-50 flex flex-col items-center justify-center bg-purple-200/75 backdrop-blur-2xl transition-opacity duration-500 dark:bg-purple-950/85"
  >
    <div class="glass-panel flex flex-col items-center gap-4 px-10 py-8 text-center">
      <img
        src="@/assets/logo_animada.svg"
        alt="Mini Mercado Ideal"
        class="h-24 w-24 animate-pulse dark:invert"
      />
      <p class="text-lg font-semibold text-purple-950 dark:text-purple-50">
        Preparando seu painel...
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'

const emit = defineEmits<{ (e: 'transition-complete'): void }>()

onMounted(() => {
  setTimeout(() => {
    emit('transition-complete')
  }, 1100)
})
</script>
