<template>
  <button
    type="button"
    class="glass-card group flex w-full items-center gap-4 p-5 text-left"
    @click="$emit('click')"
  >
    <div
      class="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl border border-white/70 shadow-sm transition-transform duration-200 group-hover:scale-105 dark:border-purple-300/20"
      :class="accentClass"
    >
      <component :is="icon" class="h-6 w-6" />
    </div>
    <div>
      <h3 class="text-base font-semibold text-slate-900 dark:text-purple-50">{{ title }}</h3>
      <p class="text-sm text-slate-600 dark:text-purple-200/75">{{ description }}</p>
    </div>
  </button>
</template>

<script setup lang="ts">
import type { Component } from 'vue'

defineProps<{
  title: string
  description: string
  icon: Component
  accentClass?: string
}>()

defineEmits<{ (e: 'click'): void }>()
</script>
