export type CategoriaEstoque = 'Alimentos' | 'Bebidas' | 'Laticínios'

export const CATEGORIAS_ESTOQUE: CategoriaEstoque[] = ['Alimentos', 'Bebidas', 'Laticínios']

export interface EstoqueDTO {
  id: number
  categoria: CategoriaEstoque
  quantidade: number
  atualizado_em?: string | null
}

export interface ProdutoDTO {
  id: number
  nome: string
  preco: number
  descricao?: string | null
  numero_nf?: string | null
  validade: string
  fornecedor?: string | null
  quantidade_minima: number
  estoque: EstoqueDTO
  baixo_estoque: boolean
  expirando_em_breve: boolean
}

export interface ProdutoCreatePayload {
  nome: string
  categoria: CategoriaEstoque
  preco: number
  quantidade: number
  quantidade_minima: number
  validade: string
  descricao?: string | null
  numero_nf?: string | null
  fornecedor?: string | null
}

export interface ProdutoUpdatePayload {
  nome?: string
  categoria?: CategoriaEstoque
  preco?: number
  quantidade?: number
  quantidade_minima?: number
  validade?: string
  descricao?: string | null
  numero_nf?: string | null
  fornecedor?: string | null
}

export interface CartItem {
  produto: ProdutoDTO
  quantidade: number
}

export interface CheckoutResponse {
  mensagem: string
  itens_processados: number
  produtos_atualizados: ProdutoDTO[]
}

export interface PdfImportItemResponse {
  arquivo: string
  nome_produto?: string | null
  cadastrado: boolean
  mensagem: string
  produto_id?: number | null
}

export interface EmailCollectResponse {
  total_processados: number
  cadastrados: number
  itens: PdfImportItemResponse[]
}
