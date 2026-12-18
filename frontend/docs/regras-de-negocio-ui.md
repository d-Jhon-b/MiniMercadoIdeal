# Regras de Negócio e Fluxos de Interface — Frontend

> **Data da atualização:** 17/12/2026

---

## 1. Autenticação, Sessão e Guards de Rota
- **Rotas de Visitante (`/login`, `/cadastro`):** Redirecionam automaticamente para `/dashboard` se o usuário já estiver autenticado (`useAuthStore.isAuthenticated`).
- **Rotas Protegidas (`/dashboard`, `/produtos`, `/estoque`, `/checkout`, `/notificacoes`):** Exigem sessão ativa; qualquer resposta `401 Unauthorized` da API limpa automaticamente o `localStorage` e redireciona para `/login`.
- **Validação no Cadastro:** Email validado por formato e senha com mínimo de 8 caracteres (espelhando **RN03** do backend).
- **Indicador de Perfil:** A Navbar exibe o e-mail e o badge de perfil (`ADMIN` ou `OPERADOR`) do usuário logado.

## 2. Dashboard em Tempo Real
- Ao montar `Dashboard.vue`, os dados reais são carregados via `GET /dashboard/stats` e a conexão WebSocket autenticada (`WS /ws/dashboard?token=<JWT>`) é aberta automaticamente.
- Um badge na barra superior informa o status da conexão (**Tempo real ativo** vs. **Sincronização REST**), com reconexão automática a cada 5s caso a sessão continue ativa.
- A tabela de atividades recentes suporta filtro instantâneo e paginação client-side.

## 3. Cadastro de Produtos e Importação de NF-e PDF
- **Cadastro Manual:** Exige nome, categoria (`Alimentos`, `Bebidas`, `Laticínios`), quantidade inicial ≥ 0, preço ≥ 0, quantidade mínima ≥ 0 e data de validade.
- **Upload Direto de PDF:** Aceita `.pdf`, envia como `multipart/form-data` para `POST /produtos/importar-pdf` e exibe o resultado item a item sem bloquear a interface.
- **Coleta IMAP:** Aciona `POST /produtos/coletar-emails` e informa de forma amigável caso o IMAP esteja desabilitado no ambiente.

## 4. Inventário (Estoque) e Checkout
- **Filtros de Estoque:** Busca combinada por nome/fornecedor, categoria e status (`Em Estoque`, `Baixo Estoque`, `Expirando`), com modal Liquid Glass para edição rápida e atualização imediata do Pinia store.
- **Checkout Seguro:** Impede adicionar ao carrinho quantidade acima do estoque disponível do produto e calcula o total estimado em tempo real antes de acionar `POST /produtos/checkout`.

## 5. Notificações Persistidas
- Filtros rápidos (`Todas`, `Baixo Estoque`, `Validade Próxima`).
- Marcar uma notificação ou todas como lidas chama `POST /notificacoes/{id}/lida` ou `POST /notificacoes/marcar-todas-lidas`, atualizando imediatamente o contador na Sidebar e na Navbar.
