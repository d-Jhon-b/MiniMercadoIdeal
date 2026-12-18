<template>
  <div class="grid grid-cols-1 gap-6 xl:grid-cols-2">
    <!-- Registro Manual -->
    <div class="glass-panel p-6">
      <h2 class="mb-5 text-lg font-semibold text-slate-900 dark:text-purple-50">
        Registro Manual de Produto
      </h2>

      <form class="space-y-4" @submit.prevent="handleManualRegister">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Nome do Produto
            </label>
            <input v-model="manualForm.nome" type="text" required class="glass-input" />
          </div>

          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Categoria
            </label>
            <select v-model="manualForm.categoria" required class="glass-input">
              <option v-for="category in CATEGORIAS_ESTOQUE" :key="category" :value="category">
                {{ category }}
              </option>
            </select>
          </div>
        </div>

        <div>
          <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
            Descrição
          </label>
          <textarea v-model="manualForm.descricao" rows="2" class="glass-input" />
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Quantidade Inicial
            </label>
            <input
              v-model.number="manualForm.quantidade"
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
              v-model.number="manualForm.preco"
              type="number"
              min="0"
              step="0.01"
              required
              class="glass-input"
            />
          </div>

          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Qtd. Mínima
            </label>
            <input
              v-model.number="manualForm.quantidade_minima"
              type="number"
              min="0"
              required
              class="glass-input"
            />
          </div>
        </div>

        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Validade
            </label>
            <input v-model="manualForm.validade" type="date" required class="glass-input" />
          </div>

          <div>
            <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
              Número da Nota Fiscal
            </label>
            <input v-model="manualForm.numero_nf" type="text" class="glass-input" />
          </div>
        </div>

        <div>
          <label class="mb-1 block text-xs font-medium text-slate-600 dark:text-purple-200">
            Fornecedor
          </label>
          <input v-model="manualForm.fornecedor" type="text" class="glass-input" />
        </div>

        <div class="flex flex-col justify-end gap-3 pt-2 sm:flex-row">
          <button type="button" class="glass-btn-secondary" @click="resetForm">Limpar</button>
          <button type="submit" :disabled="isSubmitting" class="glass-btn-primary">
            {{ isSubmitting ? 'Registrando...' : 'Registrar Produto' }}
          </button>
        </div>
      </form>
    </div>

    <!-- Importação de PDF & IMAP -->
    <div class="space-y-6">
      <div class="glass-panel p-6">
        <div class="mb-4 flex items-center gap-3">
          <div
            class="flex h-10 w-10 items-center justify-center rounded-2xl bg-purple-200/80 text-purple-700 dark:bg-purple-500/25 dark:text-purple-200"
          >
            <DocumentArrowUpIcon class="h-5 w-5" />
          </div>
          <div>
            <h2 class="text-lg font-semibold text-slate-900 dark:text-purple-50">
              Importar Nota Fiscal (PDF)
            </h2>
            <p class="text-xs text-slate-600 dark:text-purple-200/75">
              Processamento 100% em memória com validação de assinatura PDF (máx. 5 MB)
            </p>
          </div>
        </div>

        <label
          class="flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed border-purple-300/80 bg-white/40 p-6 text-center transition-colors hover:border-purple-500 hover:bg-white/60 dark:border-purple-400/30 dark:bg-purple-950/40 dark:hover:bg-purple-900/40"
        >
          <DocumentTextIcon class="mb-2 h-8 w-8 text-purple-500" />
          <span class="text-sm font-medium text-slate-700 dark:text-purple-100">
            {{ selectedFile ? selectedFile.name : 'Clique para selecionar um arquivo PDF' }}
          </span>
          <span class="mt-1 text-xs text-slate-500 dark:text-purple-300/70">
            Apenas arquivos .pdf
          </span>
          <input type="file" accept="application/pdf,.pdf" class="hidden" @change="onFileSelect" />
        </label>

        <div class="mt-4 flex flex-wrap gap-3">
          <button
            type="button"
            :disabled="!selectedFile || isImportingPdf"
            class="glass-btn-primary flex-1"
            @click="handlePdfUpload"
          >
            {{ isImportingPdf ? 'Extraindo dados...' : 'Importar PDF Selecionado' }}
          </button>

          <button
            type="button"
            :disabled="isCollectingEmail"
            class="glass-btn-secondary"
            @click="handleCollectEmails"
          >
            <EnvelopeOpenIcon class="mr-2 h-4 w-4" />
            {{ isCollectingEmail ? 'Coletando...' : 'Sincronizar IMAP' }}
          </button>
        </div>

        <div
          v-if="importResults.length > 0"
          class="mt-5 space-y-2 rounded-2xl border border-white/70 bg-white/45 p-4 text-xs dark:border-purple-300/15 dark:bg-purple-950/50"
        >
          <p class="font-semibold text-slate-800 dark:text-purple-100">Resultado do Processamento</p>
          <ul class="space-y-1.5">
            <li
              v-for="(item, index) in importResults"
              :key="index"
              class="flex items-start justify-between gap-2 rounded-xl bg-white/50 px-3 py-2 dark:bg-purple-900/35"
            >
              <div>
                <p class="font-medium">{{ item.arquivo }}</p>
                <p class="text-slate-600 dark:text-purple-200/80">{{ item.mensagem }}</p>
              </div>
              <span
                class="shrink-0 rounded-full px-2 py-0.5 font-semibold"
                :class="
                  item.cadastrado
                    ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-200'
                    : 'bg-amber-100 text-amber-700 dark:bg-amber-500/20 dark:text-amber-200'
                "
              >
                {{ item.cadastrado ? 'Cadastrado' : 'Ignorado' }}
              </span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  DocumentArrowUpIcon,
  DocumentTextIcon,
  EnvelopeOpenIcon,
} from '@heroicons/vue/24/outline'

import { extractErrorMessage } from '@/services/api'
import { productService } from '@/services/productService'
import { useProductStore } from '@/stores/useProductStore'
import { useToastStore } from '@/stores/useToastStore'
import {
  CATEGORIAS_ESTOQUE,
  type CategoriaEstoque,
  type PdfImportItemResponse,
} from '@/types/product'

const router = useRouter()
const productStore = useProductStore()
const toastStore = useToastStore()

const manualForm = reactive<{
  nome: string
  categoria: CategoriaEstoque
  descricao: string
  quantidade: number
  preco: number
  quantidade_minima: number
  validade: string
  numero_nf: string
  fornecedor: string
}>({
  nome: '',
  categoria: 'Alimentos',
  descricao: '',
  quantidade: 1,
  preco: 0,
  quantidade_minima: 5,
  validade: '',
  numero_nf: '',
  fornecedor: '',
})

const isSubmitting = ref(false)
const selectedFile = ref<File | null>(null)
const isImportingPdf = ref(false)
const isCollectingEmail = ref(false)
const importResults = ref<PdfImportItemResponse[]>([])

const resetForm = (): void => {
  manualForm.nome = ''
  manualForm.categoria = 'Alimentos'
  manualForm.descricao = ''
  manualForm.quantidade = 1
  manualForm.preco = 0
  manualForm.quantidade_minima = 5
  manualForm.validade = ''
  manualForm.numero_nf = ''
  manualForm.fornecedor = ''
}

const handleManualRegister = async (): Promise<void> => {
  isSubmitting.value = true
  try {
    await productStore.createProduct({
      nome: manualForm.nome.trim(),
      categoria: manualForm.categoria,
      descricao: manualForm.descricao.trim() || null,
      quantidade: manualForm.quantidade,
      preco: manualForm.preco,
      quantidade_minima: manualForm.quantidade_minima,
      validade: manualForm.validade,
      numero_nf: manualForm.numero_nf.trim() || null,
      fornecedor: manualForm.fornecedor.trim() || null,
    })
    toastStore.notify('Produto cadastrado com sucesso!', 'success')
    resetForm()
    await router.push('/estoque')
  } catch (err) {
    toastStore.notify('Erro ao cadastrar produto', 'error', extractErrorMessage(err))
  } finally {
    isSubmitting.value = false
  }
}

const onFileSelect = (event: Event): void => {
  const input = event.target as HTMLInputElement
  selectedFile.value = input.files?.[0] ?? null
}

const handlePdfUpload = async (): Promise<void> => {
  if (!selectedFile.value) return
  isImportingPdf.value = true
  try {
    const result = await productService.importPdf(selectedFile.value)
    importResults.value = [result, ...importResults.value]
    toastStore.notify(
      result.cadastrado ? 'PDF importado com sucesso!' : 'PDF processado com alerta',
      result.cadastrado ? 'success' : 'warning',
      result.mensagem,
    )
    selectedFile.value = null
  } catch (err) {
    toastStore.notify('Erro ao importar PDF', 'error', extractErrorMessage(err))
  } finally {
    isImportingPdf.value = false
  }
}

const handleCollectEmails = async (): Promise<void> => {
  isCollectingEmail.value = true
  try {
    const response = await productService.collectEmails()
    importResults.value = [...response.itens, ...importResults.value]
    toastStore.notify(
      'Coleta IMAP finalizada',
      'info',
      `${response.cadastrados} de ${response.total_processados} anexo(s) cadastrados.`,
    )
  } catch (err) {
    toastStore.notify('Coleta IMAP indisponível', 'warning', extractErrorMessage(err))
  } finally {
    isCollectingEmail.value = false
  }
}
</script>
