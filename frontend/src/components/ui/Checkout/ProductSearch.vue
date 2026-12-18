<template>
  <form class="flex gap-2" @submit.prevent="$emit('search', modelValue)">
    <div class="relative flex-1">
      <MagnifyingGlassIcon
        class="pointer-events-none absolute left-3.5 top-1/2 h-5 w-5 -translate-y-1/2 text-purple-500/80 dark:text-purple-300"
      />
      <input
        :value="modelValue"
        type="text"
        placeholder="Buscar produto pelo nome para adicionar ao carrinho..."
        class="glass-input pl-11"
        @input="onInput"
      />
    </div>
    <button type="submit" class="glass-btn-primary shrink-0 px-5">Buscar</button>
  </form>
</template>

<script setup lang="ts">
import { MagnifyingGlassIcon } from '@heroicons/vue/24/outline'

defineProps<{ modelValue: string }>()
const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
  (e: 'search', term: string): void
}>()

const onInput = (event: Event): void => {
  const value = (event.target as HTMLInputElement).value
  emit('update:modelValue', value)
  emit('search', value)
}
</script>
