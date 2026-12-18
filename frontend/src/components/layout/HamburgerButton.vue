<template>
  <button
    type="button"
    class="glass-btn-secondary !rounded-xl !p-2"
    :aria-label="isOpen ? 'Fechar menu' : 'Abrir menu'"
    @click="$emit('toggle')"
  >
    <XMarkIcon v-if="isOpen" class="h-6 w-6" />
    <Bars3Icon v-else class="h-6 w-6" />
  </button>
</template>

<script setup lang="ts">
import { Bars3Icon, XMarkIcon } from '@heroicons/vue/24/outline'

defineProps<{ isOpen: boolean }>()
defineEmits<{ (e: 'toggle'): void }>()
</script>
