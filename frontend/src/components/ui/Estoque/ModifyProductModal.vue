<template>
  <div
    v-if="show && product"
    class="fixed inset-0 z-50 flex items-center justify-center bg-purple-950/40 p-4 backdrop-blur-md"
    @click.self="$emit('close')"
  >
    <div class="glass-panel w-full max-w-lg p-6">
      <div class="mb-5 flex items-center justify-between">
        <h3 class="text-lg font-semibold text-slate-900 dark:text-purple-50">Modificar Produto</h3>
        <button
          type="button"
          class="rounded-full p-1.5 text-slate-500 hover:bg-white/60 dark:text-purple-300 dark:hover:bg-purple-800/40"
          @click="$emit('close')"
        >
          <XMarkIcon class="h-5 w-5" />
        </button>
      </div>

      <form class="space-y-4" @submit.prevent="handleSubmit">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Nome do Produto
            </label>
            <input v-model="form.nome" type="text" required class="glass-input" />
          </div>

          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Categoria
            </label>
            <select v-model="form.categoria" required class="glass-input">
              <option v-for="cat in CATEGORIAS_ESTOQUE" :key="cat" :value="cat">
                {{ cat }}
              </option>
            </select>
          </div>
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Quantidade
            </label>
            <input v-model.number="form.quantidade" type="number" min="0" required class="glass-input" />
          </div>

          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Qtd. Mínima
            </label>
            <input
              v-model.number="form.quantidade_minima"
              type="number"
              min="0"
              required
              class="glass-input"
            />
          </div>

          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Preço (R$)
            </label>
            <input
              v-model.number="form.preco"
              type="number"
              min="0"
              step="0.01"
              required
              class="glass-input"
            />
          </div>
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Fornecedor
            </label>
            <input v-model="form.fornecedor" type="text" class="glass-input" />
          </div>

          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Validade
            </label>
            <input v-model="form.validade" type="date" required class="glass-input" />
          </div>
        </div>

        <div class="flex justify-end gap-3 pt-2">
          <button type="button" class="glass-btn-secondary" @click="$emit('close')">
            Cancelar
          </button>
          <button type="submit" class="glass-btn-primary">Salvar Alterações</button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, watch } from 'vue'
import { XMarkIcon } from '@heroicons/vue/24/outline'

import {
  CATEGORIAS_ESTOQUE,
  type CategoriaEstoque,
  type ProdutoDTO,
  type ProdutoUpdatePayload,
} from '@/types/product'

const props = defineProps<{
  show: boolean
  product: ProdutoDTO | null
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'save', payload: { id: number; data: ProdutoUpdatePayload }): void
}>()

const form = reactive<{
  nome: string
  categoria: CategoriaEstoque
  quantidade: number
  quantidade_minima: number
  preco: number
  fornecedor: string
  validade: string
}>({
  nome: '',
  categoria: 'Alimentos',
  quantidade: 0,
  quantidade_minima: 0,
  preco: 0,
  fornecedor: '',
  validade: '',
})

watch(
  () => props.product,
  (item) => {
    if (!item) return
    form.nome = item.nome
    form.categoria = item.estoque.categoria
    form.quantidade = item.estoque.quantidade
    form.quantidade_minima = item.quantidade_minima
    form.preco = item.preco
    form.fornecedor = item.fornecedor || ''
    form.validade = item.validade
  },
  { immediate: true },
)

const handleSubmit = (): void => {
  if (!props.product) return
  emit('save', {
    id: props.product.id,
    data: {
      nome: form.nome.trim(),
      categoria: form.categoria,
      quantidade: form.quantidade,
      quantidade_minima: form.quantidade_minima,
      preco: form.preco,
      fornecedor: form.fornecedor.trim() || null,
      validade: form.validade,
    },
  })
}
</script>
