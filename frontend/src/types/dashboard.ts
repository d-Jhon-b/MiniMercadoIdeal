export type TipoAtividade = 'Adição' | 'Atualização' | 'Saída' | 'Alerta' | 'Exclusão'

export interface AtividadeDTO {
  id: number
  tipo: TipoAtividade
  descricao: string
  quantidade: number
  data_hora?: string | null
}

export interface DashboardStatsDTO {
  total_produtos: number
  produtos_baixo_estoque: number
  saida_produtos: number
  atividades_recentes: AtividadeDTO[]
}
