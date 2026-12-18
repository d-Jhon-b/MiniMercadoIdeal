<template>
  <button
    type="button"
    class="glass-card flex w-full items-center justify-between p-5 text-left"
    @click="$emit('click')"
  >
    <div>
      <p class="text-xs font-medium uppercase tracking-wider text-slate-500 dark:text-purple-300/80">
        {{ title }}
      </p>
      <p class="mt-2 text-3xl font-bold tracking-tight text-slate-900 dark:text-white">
        {{ value }}
      </p>
      <p v-if="subtitle" class="mt-1 text-xs text-slate-500 dark:text-purple-200/75">
        {{ subtitle }}
      </p>
    </div>
    <div
      class="flex h-12 w-12 items-center justify-center rounded-2xl border border-white/70 shadow-sm backdrop-blur-md dark:border-purple-300/20"
      :class="accentClass"
    >
      <component :is="icon" class="h-6 w-6" />
    </div>
  </button>
</template>

<script setup lang="ts">
import type { Component } from 'vue'

defineProps<{
  title: string
  value: number | string
  icon: Component
  accentClass?: string
  subtitle?: string
}>()

defineEmits<{ (e: 'click'): void }>()
</script>
