# Auditoria Crítica de Segurança — Backend

> **Data da auditoria:** 17/12/2026  
> **Escopo:** Código legado (PI 2º Semestre Fatec) vs. Release v2.0.0

---

## 1. Matriz de Vulnerabilidades Encontradas e Mitigações Aplicadas

| ID | Severidade | Vulnerabilidade no Código Legado | Evidência Original | Mitigação Aplicada na v2.0.0 |
| :--- | :--- | :--- | :--- | :--- |
| **SEC-01** | **CRÍTICA** | Credenciais reais de Gmail (*App Password*) e banco versionadas no Git | `backend/model/produtos_model/modules_produtos_model/.env` e `backend/database/.env` rastreados sem `.env` no `.gitignore` | Arquivos removidos do rastreamento (`git rm --cached`), `.gitignore` endurecido, criados `.env.example` e orientada revogação imediata da senha de app no Google. |
| **SEC-02** | **CRÍTICA** | Senhas armazenadas e comparadas em texto puro | `usuarios_model.py` e `PROCEDURES.SQL` (`SENHA_USUARIO VARCHAR(255)` com mínimo de 3 caracteres) | Hashing **Argon2id** via `pwdlib[argon2]` (`PasswordHasherService`), comparação em tempo constante e política mínima de 8 caracteres. |
| **SEC-03** | **CRÍTICA** | `SECRET_KEY` hardcoded e bug de geração de JWT | Chave literal repetida em `main.py` e `utils/auth.py`; `usuarios_router.py` lia chaves inexistentes e emitia JWT com `id: None` | Chave carregada obrigatoriamente via `pydantic-settings` (`SECRET_KEY` ≥ 32 chars), migração de `python-jose` (descontinuado) para **`PyJWT`**, claims padronizados (`sub`, `email`, `role`, `iat`, `exp`) e expiração curta configurável (60 min). |
| **SEC-04** | **ALTA** | Broken Access Control (rotas sensíveis públicas) | `GET/PUT/DELETE /usuarios` (retornando `SELECT *` com senhas!), `POST /produtos/saida`, `GET /api/dashboard/stats` e WebSockets sem autenticação | Todas as rotas privadas protegidas por `get_current_user`; controle **RBAC (`admin`/`operador`)** e **ownership** em `/usuarios`; DTO `UsuarioPublicResponse` jamais expõe `senha_hash`; WebSockets exigem JWT válido (`WS_1008_POLICY_VIOLATION` se ausente/inválido). |
| **SEC-05** | **ALTA** | Path Traversal na gravação de anexos PDF de e-mail | `os.path.join(pasta_destino, nome_arquivo)` com nome cru do anexo IMAP | Processamento **100% em memória** (`BytesIO`) sem escrita em disco; sanitização estrita via `PurePath(name).name` + regex; validação de assinatura mágica `%PDF-` e limite de 5 MB. |
| **SEC-06** | **MÉDIA** | SQL interpolado e vazamento de detalhes internos (`str(e)`) | `f"CREATE DATABASE IF NOT EXISTS {db_config.database};"` em `db_setup.py`; `detail=str(e)` nos routers | Substituído por SQLAlchemy 2.0 parametrizado + Alembic; handler global para `DomainError` e erro genérico `500` para exceções inesperadas com log estruturado interno. |
| **SEC-07** | **MÉDIA** | Side-effect de escrita no banco durante importação de módulo | `print(inserir_atividade(...))` no nível de módulo em `produtos_model.py` | Removido completamente; aplicação construída via factory `create_app()` sem efeitos colaterais de importação. |

## 2. Recomendações Contínuas de Operação

1. **Rotação de Segredos**: Gerar `SECRET_KEY` em produção com `python -c "import secrets; print(secrets.token_urlsafe(64))"`.
2. **SSL Obrigatório no NeonTech**: Sempre incluir `?sslmode=require` na `DATABASE_URL` de produção.
3. **CORS Restrito**: Em produção, definir `CORS_ORIGINS` exatamente para o domínio da Vercel (ex.: `https://minimercadoideal.vercel.app`).
