<template>
  <div class="relative flex items-center">
    <component
      :is="icon"
      v-if="icon"
      class="pointer-events-none absolute left-3.5 h-5 w-5 text-purple-500/80 dark:text-purple-300/75"
    />
    <input
      :value="modelValue"
      :type="computedType"
      :placeholder="placeholder"
      :required="required"
      :autocomplete="autocomplete"
      class="glass-input"
      :class="{ 'pl-11': Boolean(icon), 'pr-11': showPasswordToggle }"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
      @blur="$emit('blur')"
    />
    <button
      v-if="showPasswordToggle"
      type="button"
      class="absolute right-3 text-slate-500 transition-colors hover:text-purple-600 dark:text-purple-300"
      :aria-label="isPasswordVisible ? 'Ocultar senha' : 'Mostrar senha'"
      @click="isPasswordVisible = !isPasswordVisible"
    >
      <EyeSlashIcon v-if="isPasswordVisible" class="h-5 w-5" />
      <EyeIcon v-else class="h-5 w-5" />
    </button>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, type Component } from 'vue'
import { EyeIcon, EyeSlashIcon } from '@heroicons/vue/24/outline'

const props = withDefaults(
  defineProps<{
    modelValue: string
    type?: string
    placeholder?: string
    icon?: Component
    showPasswordToggle?: boolean
    required?: boolean
    autocomplete?: string
  }>(),
  {
    type: 'text',
    placeholder: '',
    showPasswordToggle: false,
    required: false,
    autocomplete: 'off',
  },
)

defineEmits<{
  (e: 'update:modelValue', value: string): void
  (e: 'blur'): void
}>()

const isPasswordVisible = ref(false)
const computedType = computed(() =>
  props.showPasswordToggle && isPasswordVisible.value ? 'text' : props.type,
)
</script>
