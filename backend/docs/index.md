# Backend — Visão Geral da Arquitetura

> **Data da atualização:** 17/12/2026  
> **Versão:** 2.0.0  
> **Stack:** Python 3.12+ · FastAPI · SQLAlchemy 2.0 · Alembic · NeonTech (PostgreSQL) · PyJWT · Argon2id · Ruff · Pytest

---

## 1. Propósito

O backend do **Mini Mercado Ideal** expõe a API REST e os canais WebSocket em tempo real para gestão de produtos, controle de estoque, baixas atômicas (checkout), auditoria de atividades, alertas de validade/estoque baixo e importação de Notas Fiscais em PDF.

## 2. Harmonia entre Clean Architecture, MVC e POO

O projeto preserva o padrão **MVC** com **Programação Orientada a Objetos (POO)** dentro de fronteiras rigorosas de **Clean Architecture**:

| Camada | Diretório (`backend/app/`) | Papel no MVC / Clean Arch | Dependências permitidas |
| :--- | :--- | :--- | :--- |
| **Domain** | `domain/entities/`, `domain/repositories/`, `domain/enums.py`, `domain/exceptions.py` | Entidades POO puras com invariantes de negócio e contratos (`ABC`) | Nenhuma dependência externa (Python puro) |
| **Application** | `application/use_cases/`, `application/ports/` | Casos de uso em classes POO e portas de serviços externos | Apenas `domain/` e abstrações `core/` |
| **Controllers** | `controllers/` | **Controller (MVC)** — orquestra chamadas HTTP para casos de uso | `application/` e `domain/` |
| **Presentation** | `presentation/routers/`, `presentation/schemas/`, `presentation/dependencies.py` | **View / Router (MVC)** — rotas FastAPI, DTOs Pydantic v2 e DI | `controllers/`, `presentation/schemas/` |
| **Infrastructure** | `infrastructure/database/`, `infrastructure/repositories/`, `infrastructure/external/`, `infrastructure/realtime/` | **Model (ORM)** SQLAlchemy 2.0, repositórios concretos, PDF/IMAP e WebSocket | Implementa interfaces de `domain/` e `application/ports/` |

## 3. Índice da Documentação do Backend

- [Auditoria de Segurança e Correções](./auditoria-seguranca.md)
- [Regras de Negócio (RN01–RN12)](./regras-de-negocio.md)
- [Arquitetura e ADRs (Decisões Técnicas)](./arquitetura-e-adrs.md)
- [API, Banco de Dados (NeonTech) e Migrações](./api-e-banco.md)
- [Changelog & Log de Pensamento (Datado)](./changelog-log.md)
