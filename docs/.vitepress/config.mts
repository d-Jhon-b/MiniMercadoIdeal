import { defineConfig } from 'vitepress'

export default defineConfig({
  lang: 'pt-BR',
  title: 'Mini Mercado Ideal',
  description:
    'Documentação Técnica Fullstack — FastAPI (Clean Arch + MVC + NeonTech) & Vue 3 TypeScript (Liquid Glass)',
  base: '/MiniMercadoIdeal/',
  lastUpdated: true,
  themeConfig: {
    search: {
      provider: 'local',
    },
    nav: [
      { text: 'Início', link: '/' },
      { text: 'Backend', link: '/backend/' },
      { text: 'Frontend', link: '/frontend/' },
      {
        text: 'GitHub',
        link: 'https://github.com/d-Jhon-b/MiniMercadoIdeal',
      },
    ],
    sidebar: {
      '/backend/': [
        {
          text: 'Backend (FastAPI + Clean Arch)',
          items: [
            { text: 'Visão Geral', link: '/backend/' },
            { text: 'Auditoria de Segurança', link: '/backend/auditoria-seguranca' },
            { text: 'Regras de Negócio', link: '/backend/regras-de-negocio' },
            { text: 'Arquitetura & ADRs', link: '/backend/arquitetura-e-adrs' },
            { text: 'API, NeonTech & Alembic', link: '/backend/api-e-banco' },
            { text: 'Changelog & Logs', link: '/backend/changelog-log' },
          ],
        },
      ],
      '/frontend/': [
        {
          text: 'Frontend (Vue 3 TS + Liquid Glass)',
          items: [
            { text: 'Visão Geral', link: '/frontend/' },
            { text: 'Auditoria & Migração TS', link: '/frontend/auditoria-e-migracao' },
            { text: 'Design System Liquid Glass', link: '/frontend/design-system-liquid-glass' },
            { text: 'Regras de Negócio UI', link: '/frontend/regras-de-negocio-ui' },
            { text: 'Deploy (Vercel) & Testes', link: '/frontend/deploy-e-testes' },
            { text: 'Changelog & Logs', link: '/frontend/changelog-log' },
          ],
        },
      ],
    },
    socialLinks: [
      { icon: 'github', link: 'https://github.com/d-Jhon-b/MiniMercadoIdeal' },
    ],
    footer: {
      message: 'Documentação viva gerada automaticamente via VitePress & GitHub Pages.',
      copyright: 'Mini Mercado Ideal • Atualizado em 17/12/2026',
    },
  },
})
