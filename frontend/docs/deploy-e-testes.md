# Deploy (Vercel & Docker), Lint e Estratégia de Testes — Frontend

> **Data da atualização:** 17/12/2026

---

## 1. Deploy na Vercel

O projeto está pronto para importação direta na **Vercel** apontando o **Root Directory** para `frontend`:
- **Framework Preset:** Vite
- **Build Command:** `npm run build` (executa `vue-tsc --noEmit && vite build`)
- **Output Directory:** `dist`
- **SPA Rewrites e Security Headers:** Configurados em `frontend/vercel.json` (`X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `Permissions-Policy` e rewrite `/(.*) -> /index.html`).
- **Variáveis de Ambiente na Vercel:**
  ```env
  VITE_API_URL=https://sua-api-docker.onrender.com
  VITE_WS_URL=wss://sua-api-docker.onrender.com
  ```

## 2. Execução via Docker

O `frontend/Dockerfile` realiza build multi-stage (Node 22 Alpine → Nginx 1.27 Alpine com `nginx.conf` configurado para SPA + cache de assets imutáveis + headers de segurança).

## 3. Qualidade de Código e Testes Unitários

| Comando | Ferramenta | Objetivo |
| :--- | :--- | :--- |
| `npm run lint` | ESLint 9 + `eslint-plugin-vue` + `@vue/eslint-config-typescript` | Garantir padrão de código Vue 3 + TS |
| `npm run type-check` | `vue-tsc --noEmit` | Checagem estrita de tipos (`strict: true`) |
| `npm run format` | Prettier | Formatação consistente em `.ts`, `.vue` e `.css` |
| `npm run test:unit` | Vitest + `@vue/test-utils` + `jsdom` | Testes unitários de stores Pinia e componentes Liquid Glass |
| `npm run build` | `vue-tsc` + Vite 6 | Validação completa do bundle de produção |

Todos esses comandos rodam automaticamente no pipeline `.github/workflows/frontend-ci.yml` sempre que há push ou PR tocando `frontend/**`.
