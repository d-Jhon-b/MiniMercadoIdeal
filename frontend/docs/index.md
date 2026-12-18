# Frontend — Visão Geral da Arquitetura

> **Data da atualização:** 17/12/2026  
> **Versão:** 2.0.0  
> **Stack:** Vue 3.5 · TypeScript (`strict`) · Pinia 3 · Vue Router 4.5 · Tailwind CSS 3.4 · Vite 6 · Heroicons v2 · ESLint · Prettier · Vitest

---

## 1. Propósito

A aplicação SPA do **Mini Mercado Ideal** oferece uma experiência moderna inspirada na estética **Apple Liquid Glass**, mantendo a identidade original em **lavanda e roxo** (com alternância opcional para **Dark Glass** em roxo profundo), totalmente tipada em **TypeScript** e preparada para deploy contínuo na **Vercel**.

## 2. Organização Modular (`frontend/src/`)

| Diretório | Responsabilidade |
| :--- | :--- |
| `src/types/` | Contratos TypeScript (`auth.ts`, `product.ts`, `dashboard.ts`, `notification.ts`) alinhados aos schemas OpenAPI do backend |
| `src/services/` | Cliente Axios (`api.ts` com `VITE_API_URL`, interceptors JWT e tratamento 401) e serviços por domínio |
| `src/stores/` | Pinia stores reativos (`useAuthStore`, `useThemeStore`, `useToastStore`, `useProductStore`, `useDashboardStore`, `useNotificationStore`) |
| `src/router/` | Vue Router com guards tipados para rotas autenticadas e de visitantes |
| `src/components/layout/` | Shell responsivo Liquid Glass (`DefaultLayout`, `Sidebar`, `SidebarLink`, `Navbar`, `HamburgerButton`) |
| `src/components/ui/` | Componentes reutilizáveis de formulário, cards, modais, tabelas, checkout e sistema de toasts |
| `src/pages/` | Views principais: `Login`, `Cadastro`, `Dashboard`, `Produtos`, `Estoque`, `Checkout` e `Notificacoes` |
| `src/__tests__/` | Testes unitários de stores e componentes via **Vitest + `@vue/test-utils`** |

## 3. Índice da Documentação do Frontend

- [Auditoria do Legado & Migração para TypeScript](./auditoria-e-migracao.md)
- [Design System Apple Liquid Glass](./design-system-liquid-glass.md)
- [Regras de Negócio e Fluxos de Interface](./regras-de-negocio-ui.md)
- [Deploy (Vercel/Docker), Lint e Testes](./deploy-e-testes.md)
- [Changelog & Log de Pensamento (Datado)](./changelog-log.md)
