# Auditoria do Legado & Migração para TypeScript

> **Data da auditoria:** 17/12/2026  
> **Escopo:** Comparativo entre Vue 3 JS (PI 2º Semestre) e Vue 3.5 + TypeScript Strict (v2.0.0)

---

## 1. Problemas Identificados no Código Legado

| Problema | Arquivo Original | Impacto | Correção Aplicada |
| :--- | :--- | :--- | :--- |
| **Import com case errado** | `DefaultLayout.vue` (`@/components/Layout/HamburgerButton.vue`) | Quebrava build em sistemas case-sensitive (Linux, Docker, Vercel) | Corrigido para `@/components/layout/HamburgerButton.vue` com verificação `vue-tsc`. |
| **HTML quebrado** | `Notificacoes.vue` linha 4 (`</div>` sobrando) | Layout inconsistente e risco de erro de compilação Vue | Template reconstruído do zero com estrutura semântica válida. |
| **URLs hardcoded e placeholders** | `api.js` (`http://localhost:8000`), `useDashboard.js` (`ws://localhost:8000`), `useNotificationStats.js` (`'seu_websocket_url'`) | Impossibilitava deploy em nuvem (Vercel) | Centralização em `import.meta.env.VITE_API_URL` e `VITE_WS_URL` com `src/env.d.ts`. |
| **Sessão quebrada no reload** | `useAuth.js` salvava apenas `token` e exigia `user` + `token` no `loadStoredAuth()` | Usuário deslogava ao recarregar a página | `useAuthStore` persiste `token` e `user`, hidrata via `/auth/me` e trata `401` globalmente. |
| **Acoplamento com EventBus (`mitt`)** | `eventBus.js`, `Estoque.vue`, `Checkout.vue` | Fluxo de estado difícil de rastrear e testar | Substituído integralmente por **Pinia** (`useProductStore`, `useDashboardStore`, `useNotificationStore`). |
| **Arquivo sem extensão** | `src/composables/useEstoque` | Ignorado por bundlers/linters | Removido e substituído por `useProductStore.ts`. |
| **Dependências antigas** | `@heroicons/vue` v1, Vue 3.3, ausência de TS/ESLint/Testes | Sem segurança de tipos nem validação automatizada | Atualizado para Vue 3.5, Pinia 3, Heroicons v2, TypeScript `strict`, ESLint 9, Prettier e Vitest 3. |
| **UX bloqueante** | `alert()`, `confirm()` e SplashScreen travando `7500ms` no login | Experiência travada e pouco fluida | Criado `GlassToastContainer.vue` (toasts não bloqueantes) e transição suave de `1100ms`. |
