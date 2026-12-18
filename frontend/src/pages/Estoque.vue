<template>
  <div class="space-y-6">
    <div class="grid grid-cols-1 gap-4 sm:grid-cols-3">
      <SummaryCard
        title="Total de Produtos"
        :value="productStore.totalProducts"
        :icon="CubeIcon"
        accent-class="bg-blue-100/80 text-blue-600 dark:bg-blue-500/20 dark:text-blue-300"
      />
      <SummaryCard
        title="Baixo Estoque"
        :value="productStore.lowStockCount"
        :icon="BellAlertIcon"
        accent-class="bg-amber-100/80 text-amber-600 dark:bg-amber-500/20 dark:text-amber-300"
      />
      <SummaryCard
        title="Expirando em Breve"
        :value="productStore.expiringSoonCount"
        :icon="ClockIcon"
        accent-class="bg-rose-100/80 text-rose-600 dark:bg-rose-500/20 dark:text-rose-300"
      />
    </div>

    <div class="glass-panel p-5">
      <div class="mb-5 flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
        <div class="flex flex-1 flex-col gap-3 sm:flex-row">
          <div class="relative flex-1">
            <MagnifyingGlassIcon
              class="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400"
            />
            <input
              v-model="searchQuery"
              type="text"
              placeholder="Procurar produto ou fornecedor..."
              class="glass-input pl-10"
            />
          </div>

          <select v-model="selectedCategory" class="glass-input sm:w-44">
            <option value="">Todas categorias</option>
            <option v-for="cat in CATEGORIAS_ESTOQUE" :key="cat" :value="cat">
              {{ cat }}
            </option>
          </select>

          <select v-model="selectedStatus" class="glass-input sm:w-44">
            <option value="">Todos status</option>
            <option value="ok">Em Estoque</option>
            <option value="baixo">Baixo Estoque</option>
            <option value="expirando">Expirando</option>
          </select>
        </div>

        <div class="flex gap-2">
          <button type="button" class="glass-btn-secondary" @click="clearFilters">Limpar</button>
          <router-link to="/produtos" class="glass-btn-primary">
            <PlusIcon class="mr-1.5 h-4 w-4" />
            Adicionar
          </router-link>
        </div>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left text-sm">
          <thead>
            <tr
              class="border-b border-purple-200/50 text-xs uppercase text-slate-500 dark:border-purple-300/15 dark:text-purple-300/80"
            >
              <th class="px-4 py-3">Produto / Fornecedor</th>
              <th class="px-4 py-3">Categoria</th>
              <th class="px-4 py-3">Qtd.</th>
              <th class="px-4 py-3">Mínimo</th>
              <th class="px-4 py-3">Status</th>
              <th class="px-4 py-3">Validade</th>
              <th class="px-4 py-3 text-right">Ações</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-purple-100/70 dark:divide-purple-300/10">
            <tr v-if="paginatedItems.length === 0">
              <td colspan="7" class="px-4 py-8 text-center text-slate-500 dark:text-purple-300/70">
                Nenhum item encontrado no inventário.
              </td>
            </tr>
            <tr
              v-for="item in paginatedItems"
              :key="item.id"
              class="transition-colors hover:bg-white/40 dark:hover:bg-purple-800/20"
            >
              <td class="px-4 py-3.5">
                <p class="font-medium text-slate-900 dark:text-purple-50">{{ item.nome }}</p>
                <p class="text-xs text-slate-500 dark:text-purple-300/70">
                  {{ item.fornecedor || 'Sem fornecedor' }}
                </p>
              </td>
              <td class="px-4 py-3.5">{{ item.estoque.categoria }}</td>
              <td class="px-4 py-3.5 font-semibold">{{ item.estoque.quantidade }}</td>
              <td class="px-4 py-3.5">{{ item.quantidade_minima }}</td>
              <td class="px-4 py-3.5">
                <span
                  class="rounded-full px-2.5 py-0.5 text-xs font-medium"
                  :class="
                    item.expirando_em_breve
                      ? 'bg-orange-100/85 text-orange-700 dark:bg-orange-500/20 dark:text-orange-200'
                      : item.baixo_estoque
                        ? 'bg-rose-100/85 text-rose-700 dark:bg-rose-500/20 dark:text-rose-200'
                        : 'bg-emerald-100/85 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-200'
                  "
                >
                  {{ item.baixo_estoque ? 'Baixo Estoque' : 'Em Estoque' }}
                  <span v-if="item.expirando_em_breve">(Expirando)</span>
                </span>
              </td>
              <td class="px-4 py-3.5 text-xs">{{ formatDateBR(item.validade) }}</td>
              <td class="px-4 py-3.5 text-right">
                <div class="inline-flex items-center gap-1.5">
                  <button
                    type="button"
                    class="glass-btn-secondary !rounded-lg !p-1.5"
                    title="Editar produto"
                    @click="openEdit(item)"
                  >
                    <PencilSquareIcon class="h-4 w-4 text-purple-600 dark:text-purple-300" />
                  </button>
                  <button
                    type="button"
                    class="glass-btn-secondary !rounded-lg !p-1.5"
                    title="Excluir produto"
                    @click="handleDelete(item)"
                  >
                    <TrashIcon class="h-4 w-4 text-rose-600 dark:text-rose-300" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div
        v-if="totalPages > 1"
        class="mt-4 flex items-center justify-between border-t border-purple-200/50 pt-4 text-xs dark:border-purple-300/15"
      >
        <span>Página {{ currentPage }} de {{ totalPages }}</span>
        <div class="flex gap-1.5">
          <button
            v-for="page in totalPages"
            :key="page"
            type="button"
            class="rounded-lg px-2.5 py-1 font-medium"
            :class="
              currentPage === page
                ? 'bg-purple-600 text-white'
                : 'border border-white/70 bg-white/50 dark:border-purple-300/20 dark:bg-purple-900/40'
            "
            @click="currentPage = page"
          >
            {{ page }}
          </button>
        </div>
      </div>
    </div>

    <ModifyProductModal
      :show="showModifyModal"
      :product="selectedItem"
      @close="showModifyModal = false"
      @save="handleSaveModification"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import {
  BellAlertIcon,
  ClockIcon,
  CubeIcon,
  MagnifyingGlassIcon,
  PencilSquareIcon,
  PlusIcon,
  TrashIcon,
} from '@heroicons/vue/24/outline'

import SummaryCard from '@/components/ui/Dashboard/SummaryCard.vue'
import ModifyProductModal from '@/components/ui/Estoque/ModifyProductModal.vue'
import { extractErrorMessage } from '@/services/api'
import { useProductStore } from '@/stores/useProductStore'
import { useToastStore } from '@/stores/useToastStore'
import { CATEGORIAS_ESTOQUE, type ProdutoDTO, type ProdutoUpdatePayload } from '@/types/product'

const productStore = useProductStore()
const toastStore = useToastStore()

const searchQuery = ref('')
const selectedCategory = ref('')
const selectedStatus = ref('')
const currentPage = ref(1)
const itemsPerPage = 10

const showModifyModal = ref(false)
const selectedItem = ref<ProdutoDTO | null>(null)

const filteredItems = computed(() => {
  return productStore.items.filter((item) => {
    if (searchQuery.value.trim()) {
      const q = searchQuery.value.toLowerCase()
      const matchesName = item.nome.toLowerCase().includes(q)
      const matchesSupplier = (item.fornecedor || '').toLowerCase().includes(q)
      if (!matchesName && !matchesSupplier) return false
    }
    if (selectedCategory.value && item.estoque.categoria !== selectedCategory.value) {
      return false
    }
    if (selectedStatus.value === 'baixo' && !item.baixo_estoque) return false
    if (selectedStatus.value === 'ok' && item.baixo_estoque) return false
    if (selectedStatus.value === 'expirando' && !item.expirando_em_breve) return false
    return true
  })
})

const totalPages = computed(() => Math.max(1, Math.ceil(filteredItems.value.length / itemsPerPage)))
const paginatedItems = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage
  return filteredItems.value.slice(start, start + itemsPerPage)
})

watch([searchQuery, selectedCategory, selectedStatus], () => {
  currentPage.value = 1
})

const clearFilters = (): void => {
  searchQuery.value = ''
  selectedCategory.value = ''
  selectedStatus.value = ''
}

const openEdit = (item: ProdutoDTO): void => {
  selectedItem.value = item
  showModifyModal.value = true
}

const handleSaveModification = async (payload: {
  id: number
  data: ProdutoUpdatePayload
}): Promise<void> => {
  try {
    await productStore.updateProduct(payload.id, payload.data)
    showModifyModal.value = false
    toastStore.notify('Produto atualizado!', 'success')
  } catch (err) {
    toastStore.notify('Falha ao atualizar', 'error', extractErrorMessage(err))
  }
}

const handleDelete = async (item: ProdutoDTO): Promise<void> => {
  try {
    await productStore.removeProduct(item.id)
    toastStore.notify('Produto removido', 'info', `'${item.nome}' excluído do estoque.`)
  } catch (err) {
    toastStore.notify('Erro ao excluir produto', 'error', extractErrorMessage(err))
  }
}

const formatDateBR = (isoDate: string): string => {
  const [year, month, day] = isoDate.split('-')
  return year && month && day ? `${day}/${month}/${year}` : isoDate
}

onMounted(() => {
  void productStore.fetchProducts()
})
</script>
