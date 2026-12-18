# Regras de Negócio — Backend

> **Data da atualização:** 17/12/2026  
> **Origem:** Consolidação das regras originais do PI Fatec + requisitos de segurança e integridade da v2.0.0

---

## Catálogo Formal (RN01 a RN12)

### Autenticação e Usuários
- **RN01 — Promoção do Primeiro Administrador:** O primeiro usuário cadastrado em uma base vazia recebe automaticamente o perfil `admin`. Todos os autocadastros subsequentes nascem com perfil `operador`.
- **RN02 — Unicidade de E-mail:** O e-mail do usuário é normalizado (`strip` + `lower`) e único no sistema (`409 Conflict` em duplicidade).
- **RN03 — Política de Senha:** Senhas devem possuir no mínimo 8 caracteres e são armazenadas exclusivamente como hash **Argon2id**.
- **RN04 — Controle de Acesso (RBAC) e Propriedade:**
  - Apenas `admin` pode listar todos os usuários (`GET /usuarios`) ou alterar `role`/`ativo` de qualquer conta.
  - Um `operador` só pode atualizar ou excluir a própria conta; qualquer tentativa sobre outro ID retorna `403 Forbidden`.

### Produtos e Estoque
- **RN05 — Unicidade de Produto e Nota Fiscal:** Não é permitido cadastrar dois produtos com o mesmo nome (case-insensitive) ou com o mesmo `numero_nf` (quando informado).
- **RN06 — Categorias Controladas:** Todo estoque pertence a uma categoria válida: `Alimentos`, `Bebidas` ou `Laticínios`.
- **RN07 — Estoque Não Negativo e Baixa Atômica:** A quantidade em estoque jamais pode ficar abaixo de zero (validado no domínio `EstoqueEntity` e por `CheckConstraint` no banco). Em operações de saída/checkout (`POST /produtos/saida` e `POST /produtos/checkout`), se a quantidade solicitada exceder o disponível, a operação falha com `400 Bad Request` (`InsufficientStockError`).
- **RN08 — Registro de Movimentação e Auditoria:** Toda criação, atualização, exclusão ou saída de produto registra automaticamente uma entrada na tabela `atividades`. Toda saída registra também uma linha em `movimentacoes` com tipo padronizado `SAIDA`.

### Alertas, Notificações e Tempo Real
- **RN09 — Critério de Baixo Estoque:** Um produto é considerado em baixo estoque quando `estoque.quantidade <= produto.quantidade_minima` (ou abaixo do `limite_baixo` informado na consulta de notificações).
- **RN10 — Critério de Validade Próxima:** Produtos cuja data de validade esteja entre hoje e `dias_validade` dias à frente (padrão: 3 dias) disparam alerta de prioridade `validade`.
- **RN11 — Persistência de Leitura por Usuário:** Marcar uma ou todas as notificações como lidas grava `(notificacao_id, usuario_id)` na tabela `notificacoes_lidas`, garantindo persistência entre sessões.

### Importação de Notas Fiscais PDF
- **RN12 — Validação Estrita de PDF e IMAP Opcional:**
  - Uploads (`POST /produtos/importar-pdf`) exigem assinatura binária `%PDF-`, tamanho máximo de 5 MB e são processados 100% em memória.
  - A coleta por e-mail (`POST /produtos/coletar-emails`) só é executada quando `IMAP_ENABLED=true`, com nomes de anexo sanitizados e sem gravação no sistema de arquivos.
