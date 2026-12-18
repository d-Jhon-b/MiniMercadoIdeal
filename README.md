# Mini Mercado Ideal — Sistema de Gerenciamento de Estoque Fullstack (v2.0)

Aplicação fullstack de gerenciamento de estoque em **Monorepo**, evoluída do Projeto Integrador (2º Semestre — Fatec) para uma arquitetura de produção com **FastAPI (Clean Architecture + MVC + POO + SQLAlchemy 2.0 / NeonTech PostgreSQL)**, **Vue 3 + TypeScript (`strict`) + Pinia + Design System Apple Liquid Glass**, **Docker**, **Vercel**, **GitHub Actions** e documentação viva publicada no **GitHub Pages (VitePress)**.

---

## Arquitetura do Monorepo

```text
.
├── backend/                     # API REST & WebSocket (Python 3.12 + FastAPI)
│   ├── app/
│   │   ├── core/                # Pydantic Settings, Argon2id, PyJWT, Logging
│   │   ├── domain/              # Entidades POO puras, Enums, Exceções e Repositórios ABC
│   │   ├── application/         # Casos de Uso (POO) e Portas externas
│   │   ├── controllers/         # Camada Controller (MVC + POO)
│   │   ├── presentation/        # FastAPI Routers, Pydantic v2 Schemas e DI
│   │   └── infrastructure/      # SQLAlchemy 2.0 ORM, Repositórios, PDF/IMAP, WebSocket Manager
│   ├── alembic/                 # Migrações PostgreSQL / NeonTech
│   ├── tests/                   # Testes unitários e de integração (Pytest)
│   ├── docs/                    # Documentação dedicada do Backend (auditoria, ADRs, RN, logs)
│   ├── pyproject.toml           # Dependências, Ruff e Pytest
│   └── Dockerfile               # Multi-stage não-root com /health
│
├── frontend/                    # SPA Vue 3.5 + TypeScript strict + Apple Liquid Glass
│   ├── src/
│   │   ├── types/               # Contratos TypeScript
│   │   ├── services/            # Cliente Axios + serviços por domínio
│   │   ├── stores/              # Pinia Stores (Auth, Theme, Toast, Products, Dashboard, Notifications)
│   │   ├── components/          # Layout & UI Liquid Glass (Light lavanda/roxo + Dark Glass)
│   │   ├── pages/               # Login, Cadastro, Dashboard, Produtos, Estoque, Checkout, Notificações
│   │   └── __tests__/           # Testes unitários (Vitest + Vue Test Utils)
│   ├── docs/                    # Documentação dedicada do Frontend (migração, Liquid Glass, RN, logs)
│   ├── vercel.json              # SPA rewrites + security headers para Vercel
│   └── Dockerfile               # Multi-stage Node 22 -> Nginx
│
├── docs/                        # Portal VitePress (agrega backend/docs + frontend/docs no GitHub Pages)
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/               # backend-ci.yml, frontend-ci.yml, pages-docs.yml
└── docker-compose.yml           # Ambiente local completo (PostgreSQL 16 + Backend + Frontend)
```

---

## Documentação Completa

- **Backend (`backend/docs/`):**
  - [Visão Geral](backend/docs/index.md) · [Auditoria de Segurança](backend/docs/auditoria-seguranca.md) · [Regras de Negócio](backend/docs/regras-de-negocio.md) · [Arquitetura & ADRs](backend/docs/arquitetura-e-adrs.md) · [API & NeonTech](backend/docs/api-e-banco.md) · [Changelog & Logs](backend/docs/changelog-log.md)
- **Frontend (`frontend/docs/`):**
  - [Visão Geral](frontend/docs/index.md) · [Auditoria & Migração TS](frontend/docs/auditoria-e-migracao.md) · [Design System Liquid Glass](frontend/docs/design-system-liquid-glass.md) · [Regras de Negócio UI](frontend/docs/regras-de-negocio-ui.md) · [Deploy & Testes](frontend/docs/deploy-e-testes.md) · [Changelog & Logs](frontend/docs/changelog-log.md)

---

## Execução Rápida

### Opção 1 — Docker Compose (Recomendado)
```bash
docker compose up --build
```
- **Frontend:** http://localhost:3000  
- **Backend API / Swagger:** http://localhost:8000/docs  

### Opção 2 — Desenvolvimento Local (NeonTech ou PostgreSQL Local)

#### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # Preencha DATABASE_URL (NeonTech) e SECRET_KEY
alembic upgrade head
uvicorn app.main:app --reload
```
Qualidade e testes:
```bash
ruff check app tests
ruff format --check app tests
pytest -v --cov=app
```

#### Frontend
```bash
cd frontend
npm ci
cp .env.example .env.local
npm run dev
```
Qualidade e testes:
```bash
npm run lint
npm run type-check
npm run test:unit
npm run build
```

#### Portal de Documentação (VitePress / GitHub Pages)
```bash
cd docs
npm ci
npm run docs:dev     # Preview local
npm run docs:build   # Build estático para GitHub Pages
```

---

## Topologia de Deploy

- **Frontend:** [Vercel](https://vercel.com) (Root Directory = `frontend`, usando `frontend/vercel.json` + `VITE_API_URL` e `VITE_WS_URL`).
- **Backend:** Container Docker (`backend/Dockerfile`) em Render / Railway / Fly.io (preservando WebSockets persistentes autenticados).
- **Banco de Dados:** [NeonTech](https://neon.tech) PostgreSQL Serverless (migrações via Alembic).
- **Documentação:** GitHub Pages via `.github/workflows/pages-docs.yml` (VitePress).

---

## Desenvolvedores (Projeto Integrador Original — Fatec)

- Allan Martins Silva (https://github.com/allanmsilva23) — Back-end
- Gabriel Marques da Silva (https://github.com/the-gabriel-marques) — Back-end
- Heitor Augusto de Carvalho Silva (https://github.com/HeitorAugustoC) — Back-end
- Jhon Deyvid Quispe Mamani (https://github.com/d-Jhon-b) — Back-end & Modernização Fullstack v2.0
- Pedro Henrique de Carvalho Silva (https://github.com/Bruxx092) — Front-end
- Roberto Tadashi Miura (https://github.com/RobertoFATEC24) — Front-end
- Vitor Luiz Soares da Silva (https://github.com/VitorVraal) — Front-end
