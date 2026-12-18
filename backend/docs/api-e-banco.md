# API, Banco de Dados (NeonTech) e Migrações

> **Data da atualização:** 17/12/2026

---

## 1. Mapa de Endpoints REST & WebSocket

### Saúde & Autenticação
| Método | Rota | Autenticação | Descrição |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Pública | Verificação de saúde do serviço (Docker/Cloud healthcheck) |
| `POST` | `/auth/register` | Pública | Cadastro de usuário (1º vira `admin`, demais `operador`) |
| `POST` | `/auth/login` | Pública | Autenticação e emissão de token JWT Bearer |
| `GET` | `/auth/me` | JWT | Retorna dados públicos do usuário autenticado |

### Usuários (RBAC + Ownership)
| Método | Rota | Autenticação | Descrição |
| :--- | :--- | :--- | :--- |
| `GET` | `/usuarios` | JWT (`admin`) | Lista todos os usuários sem expor `senha_hash` |
| `PUT` | `/usuarios/{user_id}` | JWT (dono ou `admin`) | Atualiza dados da conta (`role`/`ativo` restritos a `admin`) |
| `DELETE` | `/usuarios/{user_id}` | JWT (dono ou `admin`) | Remove a conta |

### Produtos, Estoque, Checkout e PDFs
| Método | Rota | Autenticação | Descrição |
| :--- | :--- | :--- | :--- |
| `GET` | `/produtos` | JWT | Lista todos os produtos com dados do estoque e flags de alerta |
| `GET` | `/produtos/buscar?nome=...` | JWT | Busca produtos por nome (case-insensitive) |
| `POST` | `/produtos` | JWT | Cadastra produto + estoque inicial e faz broadcast WS |
| `PUT` | `/produtos/{produto_id}` | JWT | Atualiza produto e estoque |
| `DELETE` | `/produtos/{produto_id}` | JWT | Remove produto e estoque associado |
| `POST` | `/produtos/saida` | JWT | Registra saída unitária com validação atômica de saldo |
| `POST` | `/produtos/checkout` | JWT | Processa carrinho de saída em lote |
| `POST` | `/produtos/importar-pdf` | JWT | Upload `multipart/form-data` de NF-e PDF processada em memória |
| `POST` | `/produtos/coletar-emails` | JWT | Coleta opcional via IMAP SSL sanitizada (requer `IMAP_ENABLED=true`) |

### Dashboard, Notificações e Tempo Real
| Método / Proto | Rota | Autenticação | Descrição |
| :--- | :--- | :--- | :--- |
| `GET` | `/dashboard/stats` | JWT | Total de produtos, baixo estoque, total de saídas e atividades recentes |
| `GET` | `/notificacoes` | JWT | Alertas dinâmicos de estoque baixo e validade próxima |
| `POST` | `/notificacoes/{id}/lida` | JWT | Persiste leitura da notificação para o usuário atual |
| `POST` | `/notificacoes/marcar-todas-lidas` | JWT | Marca todas as pendentes como lidas |
| `WS` | `/ws/dashboard?token=<JWT>` | JWT Query | Envia métricas reais ao conectar e recebe broadcasts em mutações |
| `WS` | `/ws/notifications?token=<JWT>` | JWT Query | Envia resumo de alertas não lidos ao conectar |

---

## 2. Configuração com NeonTech (PostgreSQL), Alembic e Render (Docker)

1. Copie `backend/.env.example` para `backend/.env` (ou cadastre nas variáveis de ambiente do Render).
2. Cole a *connection string* do seu projeto NeonTech em `DATABASE_URL`:
   ```env
   DATABASE_URL=postgresql://USER:PASSWORD@ep-xxxx-pooler.sa-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require
   DIRECT_DATABASE_URL=  # Opcional: URL direta sem "-pooler" usada pelo Alembic
   SECRET_KEY=<chave-gerada-com-secrets-token-urlsafe-64>
   ```
   - A aplicação normaliza automaticamente `postgres://` e `postgresql://` para `postgresql+psycopg://`.
   - Ao detectar `-pooler` na URL (PgBouncer do Neon em *transaction pooling*), `session.py` e `alembic/env.py` configuram automaticamente `prepare_threshold=None` no `psycopg` v3 para evitar erros de *prepared statements*.
3. **Deploy automático no Render (Docker):**
   - O arquivo `render.yaml` na raiz já define `rootDir: backend`, `dockerfilePath: ./Dockerfile` e `healthCheckPath: /health`.
   - Ao subir o container, `/app/entrypoint.sh` executa `alembic upgrade head` automaticamente contra o NeonTech e inicia o `uvicorn` respeitando `${PORT:-8000}` (porta dinâmica do Render).
   - Se `ADMIN_SEED_EMAIL` e `ADMIN_SEED_PASSWORD` estiverem preenchidos e a tabela `usuarios` estiver vazia, o primeiro usuário `admin` é criado automaticamente no *startup*.
4. **Execução local manual:**
   ```bash
   cd backend
   alembic upgrade head
   uvicorn app.main:app --reload
   ```
