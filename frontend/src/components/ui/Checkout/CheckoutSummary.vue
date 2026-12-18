<template>
  <div class="glass-panel flex flex-col gap-4 p-5">
    <div class="flex items-center justify-between">
      <h3 class="text-base font-semibold text-slate-900 dark:text-purple-50">Resumo da Saída</h3>
      <button
        v-if="cart.length > 0"
        type="button"
        class="text-xs font-medium text-rose-600 hover:underline dark:text-rose-300"
        @click="$emit('clear')"
      >
        Limpar
      </button>
    </div>

    <div v-if="cart.length === 0" class="py-8 text-center text-sm text-slate-500 dark:text-purple-300/70">
      Seu carrinho de saída está vazio.
    </div>

    <ul v-else class="divide-y divide-purple-200/50 dark:divide-purple-300/15">
      <li v-for="(item, index) in cart" :key="item.produto.id" class="flex items-center justify-between gap-3 py-3">
        <div class="min-w-0">
          <p class="truncate text-sm font-medium text-slate-900 dark:text-purple-50">
            {{ item.produto.nome }}
          </p>
          <p class="text-xs text-slate-500 dark:text-purple-300/75">
            R$ {{ item.produto.preco.toFixed(2).replace('.', ',') }} / un.
          </p>
        </div>

        <div class="flex items-center gap-1.5">
          <button
            type="button"
            class="glass-btn-secondary !h-7 !w-7 !rounded-lg !p-0"
            @click="$emit('update-quantity', { index, quantidade: item.quantidade - 1 })"
          >
            -
          </button>
          <span class="w-7 text-center text-sm font-semibold">{{ item.quantidade }}</span>
          <button
            type="button"
            class="glass-btn-secondary !h-7 !w-7 !rounded-lg !p-0"
            @click="$emit('update-quantity', { index, quantidade: item.quantidade + 1 })"
          >
            +
          </button>
          <button
            type="button"
            class="ml-1 rounded-lg p-1 text-rose-500 hover:bg-rose-100/70 dark:hover:bg-rose-500/20"
            aria-label="Remover item"
            @click="$emit('remove', index)"
          >
            <TrashIcon class="h-4 w-4" />
          </button>
        </div>
      </li>
    </ul>

    <div class="border-t border-purple-200/60 pt-4 dark:border-purple-300/15">
      <div class="mb-4 flex items-center justify-between text-sm">
        <span class="text-slate-600 dark:text-purple-200">Total estimado</span>
        <span class="text-lg font-bold text-purple-700 dark:text-purple-200">
          R$ {{ totalValue.toFixed(2).replace('.', ',') }}
        </span>
      </div>

      <button
        type="button"
        :disabled="cart.length === 0 || loading"
        class="glass-btn-primary w-full"
        @click="$emit('finalize')"
      >
        {{ loading ? 'Processando...' : 'Finalizar Saída de Estoque' }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { TrashIcon } from '@heroicons/vue/24/outline'

import type { CartItem } from '@/types/product'

const props = withDefaults(
  defineProps<{
    cart: CartItem[]
    loading?: boolean
  }>(),
  { loading: false },
)

defineEmits<{
  (e: 'remove', index: number): void
  (e: 'clear'): void
  (e: 'finalize'): void
  (e: 'update-quantity', payload: { index: number; quantidade: number }): void
}>()

const totalValue = computed(() =>
  props.cart.reduce((acc, item) => acc + item.produto.preco * item.quantidade, 0),
)
</script>
