# Changelog & Log de Processo de Pensamento — Backend

> Registro cronológico das análises, decisões e entregas aplicadas na modernização do backend.

---

## [2.0.0] — 2026-12-17

### Etapa 1 — Segurança do Repositório e Infraestrutura (`chore/repo-security-infra` · PR #1)
- **Pensamento / Diagnóstico:** A inspeção inicial revelou dois `.env` rastreados no Git (um contendo credenciais reais do Gmail) e dezenas de `.pyc`, além de ausência de Docker e CI.
- **Aplicação:**
  - Remoção dos `.env` e `__pycache__` do rastreamento Git (`git rm --cached`) e endurecimento de `.gitignore`.
  - Criação de `backend/.env.example`, `backend/Dockerfile` (multi-stage com usuário não-root e `/health`), `docker-compose.yml` com PostgreSQL 16 local e workflow `.github/workflows/backend-ci.yml`.

### Etapa 2 — Clean Architecture + MVC + POO + SQLAlchemy 2.0 (`refactor/backend-clean-arch-orm` · PR #2)
- **Pensamento / Diagnóstico:** O backend legado acoplava lógica de negócio em *stored procedures* MySQL com joins quebrados (`E.ID_ESTOQUE = P.ID_PRODUTO`) e tinha side-effect de `INSERT` ao importar `produtos_model.py`. Como NeonTech utiliza PostgreSQL, a migração para ORM era obrigatória.
- **Aplicação:**
  - Unificação de `req.txt` e `req2.txt` em `backend/pyproject.toml` com **Ruff** e **Pytest**.
  - Criação das camadas `domain/` (entidades POO puras + interfaces `ABC`), `infrastructure/database/` (SQLAlchemy 2.0 + `pool_pre_ping`), migração Alembic `0001_initial_schema` e `create_app()` em `app/main.py`.
  - Validação: `ruff check`, `ruff format --check`, `alembic upgrade head` e 7 testes passando.

### Etapa 3 — Autenticação Argon2, PyJWT e RBAC (`feat/backend-auth-rbac` · PR #3)
- **Pensamento / Diagnóstico:** Senhas em texto puro, `python-jose` abandonado, `SECRET_KEY` hardcoded e endpoints `/usuarios` públicos representavam risco crítico.
- **Aplicação:**
  - Implementação de `PasswordHasherService` (Argon2id via `pwdlib`) e `JWTService` (`PyJWT`).
  - Casos de uso e controllers OOP para `/auth/*` e `/usuarios/*` aplicando **RN01–RN04** (RBAC `admin`/`operador` + ownership).
  - Validação: 15 testes passando (94% de cobertura) e Ruff sem avisos.

### Etapa 4 — Inventário, Checkout Atômico, PDF/IMAP e WebSockets Reais (`feat/backend-inventory-realtime-pdf` · PR #4)
- **Pensamento / Diagnóstico:** O checkout anterior não impedia estoque negativo, as saídas gravavam `'SAIDA'` enquanto o dashboard buscava `'Saída'`, notificações lidas não persistiam e os WebSockets enviavam números mockados sem autenticação.
- **Aplicação:**
  - Implementação dos repositórios SQLAlchemy concretos, casos de uso e controllers para Produtos, Checkout, Dashboard e Notificações persistidas.
  - Criação de `PdfPlumberInvoiceParser` (100% em memória via `BytesIO`, validação `%PDF-`, 5 MB max) e sanitização do `ImapEmailInvoiceCollector` contra *Path Traversal*.
  - WebSockets `/ws/dashboard` e `/ws/notifications` autenticados com JWT transmitindo dados reais do banco e broadcasts automáticos.
  - Validação: 21 testes unitários e de integração passando (89% de cobertura) e Ruff 100% limpo.

### Etapa 7 — Hardening de Deploy Render + NeonTech `-pooler` (`fix/render-neon-deploy` · PR #7)
- **Pensamento / Diagnóstico:** Ao subir o container no Render Free Tier com endpoint `-pooler` do NeonTech, surgiram três requisitos críticos: (1) executar `alembic upgrade head` automaticamente no *runtime* do container, (2) respeitar a porta dinâmica `${PORT:-8000}` injetada pelo Render no `uvicorn` e no `HEALTHCHECK`, e (3) desabilitar *prepared statements* (`prepare_threshold=None`) no `psycopg` v3 para compatibilidade com o PgBouncer do Neon.
- **Aplicação:**
  - Criação de `backend/entrypoint.sh` (com LF garantido via `.gitattributes` e `sed` no `Dockerfile`) executando `alembic upgrade head` antes do `uvicorn --port ${PORT:-8000}`.
  - Suporte automático a `prepare_threshold=None` para URLs `-pooler` em `session.py` e `alembic/env.py`, além de `DIRECT_DATABASE_URL` opcional.
  - Ativação do seed idempotente de `admin` no startup (`seed_initial_admin`) e Blueprint `render.yaml` na raiz.
  - Validação: 24 testes passando, Ruff limpo, `alembic upgrade head` e build VitePress verdes.
