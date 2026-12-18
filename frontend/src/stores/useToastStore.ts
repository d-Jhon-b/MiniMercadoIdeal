import { ref } from 'vue'
import { defineStore } from 'pinia'

export type ToastVariant = 'success' | 'error' | 'info' | 'warning'

export interface ToastMessage {
  id: number
  title: string
  description?: string
  variant: ToastVariant
}

export const useToastStore = defineStore('toast', () => {
  const toasts = ref<ToastMessage[]>([])
  let nextId = 1

  function dismiss(id: number): void {
    toasts.value = toasts.value.filter((t) => t.id !== id)
  }

  function notify(title: string, variant: ToastVariant = 'info', description?: string): void {
    const id = nextId++
    toasts.value.push({ id, title, description, variant })
    setTimeout(() => dismiss(id), 4500)
  }

  return { toasts, notify, dismiss }
})
