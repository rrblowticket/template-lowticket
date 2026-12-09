# Template Low-Ticket Combo Completo

Template reutilizável e parametrizado para lançar produtos digitais low-ticket completos em minutos, pronto para deploy na **Vercel**.

Inclui em um único repositório:
1. **`pagina-vendas/`** — Página de vendas de alta conversão (Vite + React + TypeScript + Tailwind), fiel aos 12 blocos do modelo de referência + stack CRO completa (`UpsellModal`, `ExitOfferModal`, `ScrollOfferNudge`, `CHECKOUT_LINKS` Hotmart, SEO JSON-LD e tracking `rrbfyutm`).
2. **`webapp/`** — Web App entregável Mobile-First interativo com navegação por módulos, comparação lado a lado (`ORIGINAL/OK` `#10B981` vs `ALERTA/DEFEITO` `#EF4444`), checklist salvo em `localStorage`, calculadora automática de desconto e aba de bônus.
3. **`carrossel_pagina/`** — 10 imagens `.webp` (3:4, `< 120KB`) geradas automaticamente a partir das 10 melhores fichas diagramadas.
4. **`entregavel_final.pdf`** — PDF digital paginado otimizado para leitura no celular, gerado via Chromium headless com validação de imagens.

---

## Estrutura de Pastas

```text
template-lowticket/
├── config/
│   ├── theme.json          # Paleta, tipografia e raios de borda
│   ├── offer.json          # Preços, planos, links Hotmart e tracking
│   ├── sales-page.json     # Toda a copy da página de vendas (12 blocos + modais + SEO)
│   └── deliverable.json    # Módulos, fichas, textos das setas, calculadora e 6 bônus
├── scripts/
│   ├── sync-config.mjs     # Sincroniza config/*.json e injeta SEO/JSON-LD/tracking no HTML
│   ├── optimize-images.py  # Converte/redimensiona imagens para .webp (< 120KB)
│   ├── import-csv.mjs      # Importa .zip de imagens + relatorio_coleta.csv para o template
│   ├── generate-demo-assets.py # Gera mockups e diagramas padrão do template
│   ├── generate-carousel.py    # Gera as 10 fichas 3:4 em carrossel_pagina/ e na página de vendas
│   ├── generate-pdf.py         # Renderiza entregavel_final.pdf em alta nitidez
│   └── generate-template-spec-pdf.py # Gera ESPECIFICACAO_1A1_TEMPLATE_LOWTICKET.pdf para Designer/IA
├── pagina-vendas/          # App Vite da Página de Vendas (deploy raiz na Vercel)
├── webapp/                 # App Vite do Web App Entregável (deploy separado na Vercel)
├── carrossel_pagina/       # 10 imagens .webp prontas para o carrossel da página de vendas
├── entregavel_final.pdf    # PDF final otimizado para celular
├── ESPECIFICACAO_1A1_TEMPLATE_LOWTICKET.pdf # Manual 1:1 completo (layout, campos, mockups, scripts)
└── DESIGN_RULES.md         # Regras protegidas de conversão e estrutura
```

---

## Como Lançar um Novo Produto com Este Template

### 1. Instalar dependências (primeira vez)
```bash
npm --prefix pagina-vendas install
npm --prefix webapp install
```

### 2. Importar o banco de imagens + CSV do novo produto (opcional para produtos visuais)
```bash
node scripts/import-csv.mjs /caminho/para/banco_imagens.zip
```
O script lê o CSV (incluindo `TRIAGEM_TROCA.md` se houver), converte as imagens para `.webp` (< 120KB) em `webapp/public/assets/fichas/`, preserva exatamente os textos das setas e atualiza `config/deliverable.json`.

### 3. Editar os arquivos de configuração
- **`config/theme.json`**: Ajuste as cores principais (`primary`, `primaryDark`, `accent`, `ctaGreen`, `topBarBg`) e fontes da Concepção ACO.
- **`config/offer.json`**: Insira os valores, parcelas, links reais da Hotmart em `checkoutLinks` e seu ID do pixel em `tracking.pixelScriptUrl`.
- **`config/sales-page.json`**: Substitua linha por linha pela copy aprovada e atualize os caminhos das imagens.
- **`config/deliverable.json`**: Ajuste nomes dos módulos, testes de 30s, faixas de desconto e os 6 bônus.

### 4. Otimizar novos mockups (se houver imagens brutas)
```bash
python3 scripts/optimize-images.py raw_assets/mockups pagina-vendas/public/images --max-kb 120 --max-width 1200
```

### 5. Gerar Carrossel (10 fichas), PDF, especificação, sincronizar, compilar e validar
```bash
npm run generate:carousel
npm run generate:pdf
npm run build:all
npm run generate:spec
npm test
```

---

## Deploy na Vercel

Você pode publicar os dois apps no mesmo repositório criando **2 projetos na Vercel**:

1. **Projeto 1 — Página de Vendas:**
   - **Root Directory:** `pagina-vendas`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
2. **Projeto 2 — Web App (Entregável para Compradores):**
   - **Root Directory:** `webapp`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
