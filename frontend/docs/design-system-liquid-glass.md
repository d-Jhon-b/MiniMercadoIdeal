# Design System — Apple Liquid Glass (Paleta Lavanda/Roxo)

> **Data da especificação:** 17/12/2026  
> **Implementação:** `frontend/src/assets/main.css` e `frontend/tailwind.config.ts`

---

## 1. Direção Estética

O design system aplica os princípios do **Apple Liquid Glass**:
- **Translucidez em camadas:** `backdrop-filter: blur(20px–28px) saturate(175%–190%)` sobre um fundo atmosférico com *mesh gradients* suaves.
- **Reflexo especular:** Bordas luminosas finas (`1px solid rgba(255,255,255,0.75)`) combinadas com brilho interno superior (`inset 0 1px 0 rgba(255,255,255,0.8)`) para simular refração de vidro.
- **Preservação fiel da paleta original:** Mantivemos a assinatura visual **lavanda/roxo** (`purple-300` `#d8b4fe` → `purple-600` `#9333ea`) da versão acadêmica no modo **Light Glass (padrão)**, adicionando alternância para **Dark Glass** (roxo obsidiana `#100820` → `#3b0764`) na Navbar.

## 2. Tokens Principais

| Token / Classe | Modo Light Glass (Padrão) | Modo Dark Glass (Alternância) | Uso |
| :--- | :--- | :--- | :--- |
| `.liquid-canvas` | Fundo `#f4eeff` + *orbs* `#d8b4fe`, `#c084fc`, `#bfdbfe` | Fundo `#100820` + *orbs* `#9333ea/34%`, `#6b21a8/35%` | Plano de fundo global |
| `.glass-panel` | `bg-white/60`, `border-white/70`, `blur(26px)` | `bg-purple-950/45`, `border-purple-200/15` | Contêineres principais, tabelas, formulários, modais |
| `.glass-card` | `bg-white/65`, elevação suave no hover | `bg-purple-950/50`, borda `purple-300/25` no hover | Cards de resumo e atalhos do Dashboard |
| `.glass-sidebar` | `bg-purple-300/65`, `blur(28px)` (tributo ao `bg-purple-300` original) | `bg-purple-950/70` | Menu lateral fixo/drawer responsivo |
| `.glass-btn-primary` | Gradiente `purple-400` → `purple-600` + reflexo superior branco | Mesmo gradiente vibrante com glow ajustado | Ações primárias (Entrar, Cadastrar, Finalizar Saída) |
| `.glass-input` | `bg-white/70`, borda `purple-200/80`, ring `purple-400/40` | `bg-purple-950/60`, texto `purple-50` | Inputs, selects e textareas |

## 3. Acentos Semânticos Preservados

- **Total de Produtos / Atualização:** Azul translúcido (`blue-100/80`, `blue-500/20`)
- **Baixo Estoque / Alerta:** Âmbar/Amarelo translúcido (`amber-100/80`, `amber-500/20`)
- **Em Estoque / Sucesso / Saídas:** Esmeralda translúcido (`emerald-100/85`, `emerald-500/20`)
- **Erro / Validade Crítica / Exclusão:** Rosa/Vermelho translúcido (`rose-100/85`, `rose-500/20`)
