# Changelog & Log de Processo de Pensamento — Frontend

> Registro cronológico das análises, decisões e atualizações aplicadas na modernização do frontend.

---

## [2.0.0] — 2026-12-17

### Etapa 1 — Infraestrutura de Deploy e CI (`chore/repo-security-infra` · PR #1)
- **Pensamento / Diagnóstico:** O frontend não possuía `vercel.json`, `.env.example`, Dockerfile nem workflow de CI.
- **Aplicação:** Criação de `frontend/.env.example`, `frontend/vercel.json`, `frontend/Dockerfile` + `nginx.conf`, e `.github/workflows/frontend-ci.yml`.

### Etapa 5 — Migração TypeScript Strict, Pinia, Apple Liquid Glass e Vitest (`feat/frontend-ts-liquid-glass` · PR #5)
- **Pensamento / Diagnóstico:** O código legado em JavaScript continha imports quebrados em Linux (`@/components/Layout/...`), HTML inválido em `Notificacoes.vue`, URLs fixas em `localhost:8000` / `'seu_websocket_url'`, acoplamento com `mitt` EventBus e ausência de tipagem e testes.
- **Aplicação:**
  - Atualização de dependências para **Vue 3.5**, **Vue Router 4.5**, **Pinia 3**, **Heroicons v2**, **Tailwind CSS 3.4**, **TypeScript 5.7 (`strict`)**, **ESLint 9**, **Prettier** e **Vitest 3**.
  - Conversão de `postcss.config.js` para ESM compatível com `"type": "module"`.
  - Criação da camada tipada (`src/types/`, `src/services/`, `src/stores/`) substituindo completamente `mitt` e composables sem tipagem.
  - Implementação do Design System **Apple Liquid Glass** preservando a paleta lavanda/roxo original como tema Claro padrão e adicionando alternância para **Dark Glass** na Navbar.
  - Inclusão de upload direto de NF-e PDF na tela `Produtos.vue`, persistência real de notificações lidas em `Notificacoes.vue` e toasts translúcidos (`GlassToastContainer.vue`).
  - Criação de setup determinístico de `localStorage` para testes (`src/__tests__/setup.ts`) e suíte unitária em `stores.spec.ts` e `components.spec.ts`.
  - Validação: `npm run lint` (0 erros), `npm run type-check` (0 erros), `npm run test:unit` (5/5 passando) e `npm run build` (bundle gerado em 7.35s).
