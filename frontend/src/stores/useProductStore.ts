import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { productService } from '@/services/productService'
import type {
  CheckoutResponse,
  ProdutoCreatePayload,
  ProdutoDTO,
  ProdutoUpdatePayload,
} from '@/types/product'

export const useProductStore = defineStore('products', () => {
  const items = ref<ProdutoDTO[]>([])
  const isLoading = ref(false)
  const updateCount = ref(0)

  const totalProducts = computed(() => items.value.length)
  const lowStockCount = computed(() => items.value.filter((p) => p.baixo_estoque).length)
  const expiringSoonCount = computed(() => items.value.filter((p) => p.expirando_em_breve).length)
  const categories = computed(() => [...new Set(items.value.map((p) => p.estoque.categoria))])

  async function fetchProducts(): Promise<void> {
    isLoading.value = true
    try {
      items.value = await productService.list()
    } finally {
      isLoading.value = false
    }
  }

  async function createProduct(payload: ProdutoCreatePayload): Promise<ProdutoDTO> {
    const created = await productService.create(payload)
    items.value = [created, ...items.value]
    return created
  }

  async function updateProduct(id: number, payload: ProdutoUpdatePayload): Promise<ProdutoDTO> {
    const updated = await productService.update(id, payload)
    items.value = items.value.map((p) => (p.id === id ? updated : p))
    updateCount.value += 1
    return updated
  }

  async function removeProduct(id: number): Promise<void> {
    await productService.remove(id)
    items.value = items.value.filter((p) => p.id !== id)
  }

  async function checkoutItems(
    cart: Array<{ produto_id: number; quantidade: number }>,
  ): Promise<CheckoutResponse> {
    const response = await productService.checkout(cart)
    const mapUpdated = new Map(response.produtos_atualizados.map((p) => [p.id, p]))
    items.value = items.value.map((p) => mapUpdated.get(p.id) ?? p)
    return response
  }

  return {
    items,
    isLoading,
    updateCount,
    totalProducts,
    lowStockCount,
    expiringSoonCount,
    categories,
    fetchProducts,
    createProduct,
    updateProduct,
    removeProduct,
    checkoutItems,
  }
})
