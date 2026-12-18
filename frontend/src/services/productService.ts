import api from '@/services/api'
import type {
  CheckoutResponse,
  EmailCollectResponse,
  PdfImportItemResponse,
  ProdutoCreatePayload,
  ProdutoDTO,
  ProdutoUpdatePayload,
} from '@/types/product'

export const productService = {
  async list(): Promise<ProdutoDTO[]> {
    const { data } = await api.get<ProdutoDTO[]>('/produtos')
    return data
  },

  async searchByName(nome: string): Promise<ProdutoDTO[]> {
    const { data } = await api.get<ProdutoDTO[]>('/produtos/buscar', { params: { nome } })
    return data
  },

  async create(payload: ProdutoCreatePayload): Promise<ProdutoDTO> {
    const { data } = await api.post<ProdutoDTO>('/produtos', payload)
    return data
  },

  async update(id: number, payload: ProdutoUpdatePayload): Promise<ProdutoDTO> {
    const { data } = await api.put<ProdutoDTO>(`/produtos/${id}`, payload)
    return data
  },

  async remove(id: number): Promise<void> {
    await api.delete(`/produtos/${id}`)
  },

  async checkout(itens: Array<{ produto_id: number; quantidade: number }>): Promise<CheckoutResponse> {
    const { data } = await api.post<CheckoutResponse>('/produtos/checkout', { itens })
    return data
  },

  async importPdf(file: File): Promise<PdfImportItemResponse> {
    const formData = new FormData()
    formData.append('arquivo', file)
    const { data } = await api.post<PdfImportItemResponse>('/produtos/importar-pdf', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
  },

  async collectEmails(): Promise<EmailCollectResponse> {
    const { data } = await api.post<EmailCollectResponse>('/produtos/coletar-emails')
    return data
  },
}
