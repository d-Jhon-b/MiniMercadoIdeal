# Arquitetura e ADRs (Architecture Decision Records) — Backend

> **Data:** 17/12/2026

---

## ADR-001: Manutenção do Monorepo vs. Separação em Polyrepo
- **Data:** 17/12/2026  
- **Status:** Aprovado  
- **Contexto:** O projeto utiliza duas linguagens distintas (Python no backend e TypeScript/Node no frontend), levantando a questão sobre separar em dois repositórios.  
- **Decisão:** Manter **Monorepo bem isolado** (`/backend`, `/frontend`, `/docs`, `docker-compose.yml` na raiz) com pipelines GitHub Actions independentes filtrados por diretório (`paths`).  
- **Justificativa:** Trata-se de um produto único fullstack. O monorepo mantém contratos OpenAPI ↔ TypeScript sincronizados no mesmo PR, simplifica a subida local em 1 comando com Docker Compose e permite deploy independente (Vercel aponta para `frontend`, Docker aponta para `backend`, GitHub Pages aponta para `docs`).

## ADR-002: Migração de MySQL + Stored Procedures para SQLAlchemy 2.0 + Alembic (NeonTech PostgreSQL)
- **Data:** 17/12/2026  
- **Status:** Aprovado  
- **Contexto:** O backend legado dependia de MySQL local, `mysql-connector-python` sem pooling e 15 *stored procedures* com bugs. O banco em nuvem alvo é o **NeonTech (PostgreSQL Serverless)**.  
- **Decisão:** Adotar **SQLAlchemy 2.0** (ORM declarativo) + **`psycopg` v3** + **Alembic** com `pool_pre_ping=True` e `pool_recycle=300`.  
- **Consequências:** Elimina acoplamento a *stored procedures* proprietárias, habilita versionamento de schema seguro, suporta SSL nativo do NeonTech e permite suíte de testes ultrarrápida em SQLite in-memory.

## ADR-003: Clean Architecture + MVC + POO no FastAPI
- **Data:** 17/12/2026  
- **Status:** Aprovado  
- **Decisão:** Separar entidades puras de domínio (`domain/entities/`) dos modelos ORM (`infrastructure/database/models.py`), mantendo classes Controller (`controllers/`) como camada de orquestração MVC entre routers FastAPI (`presentation/`) e casos de uso (`application/use_cases/`).  
- **Consequências:** Alta testabilidade unitária (domínio e casos de uso não dependem de FastAPI nem banco real) e organização clara para manutenção acadêmica e profissional.

## ADR-004: Hospedagem do Backend em Container Docker (preservando WebSockets)
- **Data:** 17/12/2026  
- **Status:** Aprovado  
- **Contexto:** Funções serverless da Vercel não mantêm conexões WebSocket persistentes.  
- **Decisão:** Preparar o backend com `Dockerfile` multi-stage não-root pronto para Render, Railway ou Fly.io (mantendo WebSockets reais autenticados `/ws/dashboard` e `/ws/notifications`), enquanto o frontend vai para a Vercel.

## ADR-005: Padronização de Qualidade com Ruff + Pytest
- **Data:** 17/12/2026  
- **Status:** Aprovado  
- **Decisão:** Substituir `req.txt`/`req2.txt` por `pyproject.toml`, adotando **Ruff** (lint + format + regras de segurança Bandit `S`) e **Pytest + pytest-cov** no CI.
