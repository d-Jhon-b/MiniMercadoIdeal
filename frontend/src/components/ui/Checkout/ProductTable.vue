<template>
  <div class="mt-4 overflow-x-auto">
    <table class="w-full text-left text-sm">
      <thead>
        <tr class="border-b border-purple-200/60 text-xs uppercase text-slate-500 dark:border-purple-300/15 dark:text-purple-300/80">
          <th class="px-4 py-3">Produto</th>
          <th class="px-4 py-3">Categoria</th>
          <th class="px-4 py-3">Disponível</th>
          <th class="px-4 py-3">Preço</th>
          <th class="px-4 py-3 text-right">Ação</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-purple-100/70 dark:divide-purple-300/10">
        <tr v-if="products.length === 0">
          <td colspan="5" class="px-4 py-8 text-center text-slate-500 dark:text-purple-300/70">
            Nenhum produto encontrado. Digite um nome acima para pesquisar no estoque.
          </td>
        </tr>
        <tr
          v-for="product in products"
          :key="product.id"
          class="transition-colors hover:bg-white/45 dark:hover:bg-purple-800/25"
        >
          <td class="px-4 py-3">
            <p class="font-medium text-slate-900 dark:text-purple-50">{{ product.nome }}</p>
            <p class="text-xs text-slate-500 dark:text-purple-300/70">
              {{ product.fornecedor || 'Sem fornecedor' }}
            </p>
          </td>
          <td class="px-4 py-3">{{ product.estoque.categoria }}</td>
          <td class="px-4 py-3">
            <span
              class="rounded-full px-2.5 py-0.5 text-xs font-medium"
              :class="
                product.estoque.quantidade === 0
                  ? 'bg-rose-100/80 text-rose-700 dark:bg-rose-500/20 dark:text-rose-200'
                  : product.baixo_estoque
                    ? 'bg-amber-100/80 text-amber-700 dark:bg-amber-500/20 dark:text-amber-200'
                    : 'bg-emerald-100/80 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-200'
              "
            >
              {{ product.estoque.quantidade }} un.
            </span>
          </td>
          <td class="px-4 py-3 font-medium">
            R$ {{ product.preco.toFixed(2).replace('.', ',') }}
          </td>
          <td class="px-4 py-3 text-right">
            <button
              type="button"
              :disabled="product.estoque.quantidade <= 0"
              class="glass-btn-primary !rounded-xl !px-3 !py-1.5 text-xs"
              @click="$emit('add-to-cart', product)"
            >
              Adicionar
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup lang="ts">
import type { ProdutoDTO } from '@/types/product'

defineProps<{ products: ProdutoDTO[] }>()
defineEmits<{ (e: 'add-to-cart', product: ProdutoDTO): void }>()
</script>
