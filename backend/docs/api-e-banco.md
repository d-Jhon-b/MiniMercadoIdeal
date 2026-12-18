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

## 2. Configuração com NeonTech (PostgreSQL) e Alembic

1. Copie `backend/.env.example` para `backend/.env`.
2. Cole a *connection string* do seu projeto NeonTech em `DATABASE_URL`:
   ```env
   DATABASE_URL=postgresql+psycopg://USER:PASSWORD@ep-xxxx.us-east-2.aws.neon.tech/neondb?sslmode=require
   SECRET_KEY=<chave-gerada-com-secrets-token-urlsafe-64>
   ```
   *(A configuração normaliza automaticamente prefixos `postgres://` ou `postgresql://` para `postgresql+psycopg://`.)*
3. Execute as migrações:
   ```bash
   cd backend
   alembic upgrade head
   ```
4. Inicie a API:
   ```bash
   uvicorn app.main:app --reload
   ```
