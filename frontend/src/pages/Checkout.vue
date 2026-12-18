<template>
  <div class="grid grid-cols-1 gap-6 lg:grid-cols-3">
    <div class="glass-panel p-5 lg:col-span-2">
      <h2 class="mb-4 text-lg font-semibold text-slate-900 dark:text-purple-50">
        Saída de Estoque / Checkout
      </h2>
      <ProductSearch v-model="searchTerm" @search="handleSearch" />
      <ProductTable :products="results" @add-to-cart="addToCart" />
    </div>

    <div class="lg:col-span-1">
      <div class="sticky top-24">
        <CheckoutSummary
          :cart="cart"
          :loading="isFinalizing"
          @remove="removeFromCart"
          @clear="clearCart"
          @update-quantity="updateQuantity"
          @finalize="finalizeCheckout"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'

import CheckoutSummary from '@/components/ui/Checkout/CheckoutSummary.vue'
import ProductSearch from '@/components/ui/Checkout/ProductSearch.vue'
import ProductTable from '@/components/ui/Checkout/ProductTable.vue'
import { extractErrorMessage } from '@/services/api'
import { productService } from '@/services/productService'
import { useProductStore } from '@/stores/useProductStore'
import { useToastStore } from '@/stores/useToastStore'
import type { CartItem, ProdutoDTO } from '@/types/product'

const productStore = useProductStore()
const toastStore = useToastStore()

const searchTerm = ref('')
const results = ref<ProdutoDTO[]>([])
const cart = ref<CartItem[]>([])
const isFinalizing = ref(false)

const handleSearch = async (term: string): Promise<void> => {
  if (!term.trim()) {
    results.value = productStore.items
    return
  }
  try {
    results.value = await productService.searchByName(term.trim())
  } catch {
    results.value = []
  }
}

const addToCart = (product: ProdutoDTO): void => {
  const existing = cart.value.find((item) => item.produto.id === product.id)
  if (existing) {
    if (existing.quantidade >= product.estoque.quantidade) {
      toastStore.notify('Limite de estoque atingido', 'warning')
      return
    }
    existing.quantidade += 1
  } else {
    cart.value.push({ produto: product, quantidade: 1 })
  }
}

const removeFromCart = (index: number): void => {
  cart.value.splice(index, 1)
}

const updateQuantity = ({ index, quantidade }: { index: number; quantidade: number }): void => {
  const item = cart.value[index]
  if (!item) return
  if (quantidade < 1) {
    removeFromCart(index)
    return
  }
  if (quantidade > item.produto.estoque.quantidade) {
    toastStore.notify('Quantidade superior ao estoque disponível', 'warning')
    return
  }
  item.quantidade = quantidade
}

const clearCart = (): void => {
  cart.value = []
}

const finalizeCheckout = async (): Promise<void> => {
  if (cart.value.length === 0) return
  isFinalizing.value = true
  try {
    await productStore.checkoutItems(
      cart.value.map((item) => ({
        produto_id: item.produto.id,
        quantidade: item.quantidade,
      })),
    )
    toastStore.notify('Saída registrada com sucesso!', 'success')
    clearCart()
    await handleSearch(searchTerm.value)
  } catch (err) {
    toastStore.notify('Erro ao finalizar saída', 'error', extractErrorMessage(err))
  } finally {
    isFinalizing.value = false
  }
}

onMounted(async () => {
  await productStore.fetchProducts()
  results.value = productStore.items
})
</script>
