<template>
  <div class="pointer-events-none fixed bottom-4 right-4 z-50 flex w-full max-w-sm flex-col gap-2.5 px-4 sm:px-0">
    <TransitionGroup
      enter-active-class="transform transition duration-300 ease-out"
      enter-from-class="translate-y-3 opacity-0 scale-95"
      enter-to-class="translate-y-0 opacity-100 scale-100"
      leave-active-class="transform transition duration-200 ease-in"
      leave-from-class="opacity-100 scale-100"
      leave-to-class="translate-y-2 opacity-0 scale-95"
    >
      <div
        v-for="toast in toastStore.toasts"
        :key="toast.id"
        class="glass-panel pointer-events-auto flex items-start justify-between gap-3 !rounded-2xl p-4"
        :class="variantBorder(toast.variant)"
      >
        <div>
          <p class="text-sm font-semibold text-slate-900 dark:text-purple-50">{{ toast.title }}</p>
          <p v-if="toast.description" class="mt-0.5 text-xs text-slate-600 dark:text-purple-200/80">
            {{ toast.description }}
          </p>
        </div>
        <button
          type="button"
          class="rounded-full p-1 text-slate-400 hover:bg-white/50 hover:text-slate-600 dark:hover:bg-purple-800/40"
          @click="toastStore.dismiss(toast.id)"
        >
          <XMarkIcon class="h-4 w-4" />
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup lang="ts">
import { XMarkIcon } from '@heroicons/vue/24/outline'

import { useToastStore, type ToastVariant } from '@/stores/useToastStore'

const toastStore = useToastStore()

const variantBorder = (variant: ToastVariant): string => {
  const map: Record<ToastVariant, string> = {
    success: '!border-emerald-400/60',
    error: '!border-rose-400/60',
    warning: '!border-amber-400/60',
    info: '!border-purple-400/60',
  }
  return map[variant]
}
</script>
