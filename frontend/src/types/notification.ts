export type TipoNotificacao = 'baixo-estoque' | 'validade'

export interface NotificacaoDTO {
  id: string
  titulo: string
  mensagem: string
  tipo: TipoNotificacao
  lida: boolean
  produto_id?: number | null
}

export interface NotificacaoListResponse {
  total_nao_lidas: number
  notificacoes: NotificacaoDTO[]
}
